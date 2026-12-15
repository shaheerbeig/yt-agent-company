"""Factory core: SQLite job queue, resource broker (rate limits / quotas), source health, cache.

All state lives in ops/factory.db so many worker processes can share it safely (WAL mode).
"""
import random, json, os, sqlite3, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.environ.get("FACTORY_DB") or os.path.join(ROOT, "ops", "factory.db")
SOURCES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources.json"), encoding="utf-8"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run TEXT NOT NULL, stage TEXT NOT NULL, kind TEXT NOT NULL, key TEXT NOT NULL,
  payload TEXT NOT NULL, priority INTEGER NOT NULL DEFAULT 5,
  status TEXT NOT NULL DEFAULT 'queued',          -- queued | running | done | failed
  attempts INTEGER NOT NULL DEFAULT 0, max_attempts INTEGER NOT NULL DEFAULT 3,
  not_before REAL NOT NULL DEFAULT 0, worker TEXT, result TEXT, error TEXT,
  created REAL NOT NULL, started REAL, finished REAL,
  UNIQUE(run, kind, key)
);
CREATE INDEX IF NOT EXISTS jobs_pick ON jobs(status, priority, id);
CREATE TABLE IF NOT EXISTS buckets (name TEXT PRIMARY KEY, tokens REAL NOT NULL, updated REAL NOT NULL);
CREATE TABLE IF NOT EXISTS sources (
  name TEXT PRIMARY KEY, state TEXT NOT NULL DEFAULT 'up', errors INTEGER NOT NULL DEFAULT 0,
  ok INTEGER NOT NULL DEFAULT 0, last_error TEXT, paused_until REAL NOT NULL DEFAULT 0, updated REAL);
CREATE TABLE IF NOT EXISTS usage (source TEXT, day TEXT, used REAL NOT NULL DEFAULT 0, PRIMARY KEY(source, day));
CREATE TABLE IF NOT EXISTS workers (
  id TEXT PRIMARY KEY, pid INTEGER, state TEXT, job_id INTEGER, job_label TEXT, beat REAL, started REAL, done INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS cache (kind TEXT, key TEXT, result TEXT, ts REAL, PRIMARY KEY(kind, key));
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);
"""


def connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    con = sqlite3.connect(DB_PATH, timeout=30, isolation_level=None)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA busy_timeout=30000")
    for i in range(60):  # several processes may open a brand-new database at once
        try:
            if con.execute("PRAGMA journal_mode").fetchone()[0].lower() != "wal":
                con.execute("PRAGMA journal_mode=WAL")
            con.executescript(SCHEMA)
            break
        except sqlite3.OperationalError as e:
            if "locked" not in str(e) or i == 59:
                raise
            time.sleep(0.25 + random.random() * 0.25)
    return con


def now():
    return time.time()


# ---------- queue ----------
def enqueue(con, kind, payload, run="default", stage="misc", priority=5, key=None, max_attempts=3):
    """Add a job. Duplicate (run, kind, key) is ignored. Returns True if added."""
    from .jobs import HANDLERS, job_key
    if kind not in HANDLERS:
        raise ValueError(f"unknown job kind {kind!r}; known: {sorted(HANDLERS)}")
    key = key or job_key(kind, payload)
    cur = con.execute(
        "INSERT OR IGNORE INTO jobs(run, stage, kind, key, payload, priority, max_attempts, created) VALUES (?,?,?,?,?,?,?,?)",
        (run, stage, kind, key, json.dumps(payload, ensure_ascii=False), priority, max_attempts, now()))
    return cur.rowcount > 0


def claim(con, worker_id):
    """Atomically take the next runnable job whose source is not paused and not at its concurrency limit."""
    from .jobs import source_of
    con.execute("BEGIN IMMEDIATE")
    try:
        paused = {r["name"] for r in con.execute("SELECT name FROM sources WHERE paused_until > ?", (now(),))}
        running = {}
        for r in con.execute("SELECT kind, COUNT(*) n FROM jobs WHERE status='running' GROUP BY kind"):
            s = source_of(r["kind"]); running[s] = running.get(s, 0) + r["n"]
        rows = con.execute("SELECT * FROM jobs WHERE status='queued' AND not_before <= ? ORDER BY priority, id LIMIT 200", (now(),)).fetchall()
        for job in rows:
            s = source_of(job["kind"])
            if s in paused or running.get(s, 0) >= SOURCES[s]["max_concurrency"]:
                continue
            con.execute("UPDATE jobs SET status='running', worker=?, started=?, attempts=attempts+1 WHERE id=?",
                        (worker_id, now(), job["id"]))
            con.execute("COMMIT")
            job = dict(job); job["attempts"] += 1; job["status"] = "running"; job["worker"] = worker_id
            return job
        con.execute("COMMIT")
        return None
    except Exception:
        con.execute("ROLLBACK")
        raise


def finish(con, job_id, result):
    con.execute("UPDATE jobs SET status='done', result=?, error=NULL, finished=? WHERE id=?",
                (json.dumps(result, ensure_ascii=False), now(), job_id))


def fail(con, job, error, retry_in=30):
    if job["attempts"] < job["max_attempts"]:
        con.execute("UPDATE jobs SET status='queued', worker=NULL, error=?, not_before=? WHERE id=?",
                    (str(error)[:500], now() + retry_in * job["attempts"], job["id"]))
    else:
        con.execute("UPDATE jobs SET status='failed', error=?, finished=? WHERE id=?", (str(error)[:500], now(), job["id"]))


def requeue_orphans(con, live_worker_ids):
    """Jobs held by workers that died go back to the queue."""
    rows = con.execute("SELECT id, worker FROM jobs WHERE status='running'").fetchall()
    n = 0
    for r in rows:
        if r["worker"] not in live_worker_ids:
            con.execute("UPDATE jobs SET status='queued', worker=NULL WHERE id=?", (r["id"],)); n += 1
    return n


# ---------- resource broker ----------
def acquire(con, source, cost=1.0, wait=True):
    """Token bucket per source (rate_per_sec, burst) plus optional daily quota. Blocks until allowed."""
    cfg = SOURCES[source]
    while True:
        con.execute("BEGIN IMMEDIATE")
        try:
            day = time.strftime("%Y-%m-%d", time.gmtime())
            if cfg.get("daily_units"):
                used = con.execute("SELECT used FROM usage WHERE source=? AND day=?", (source, day)).fetchone()
                if used and used["used"] + cost > cfg["daily_units"]:
                    con.execute("COMMIT")
                    raise QuotaExhausted(f"{source}: daily quota of {cfg['daily_units']} used up")
            row = con.execute("SELECT tokens, updated FROM buckets WHERE name=?", (source,)).fetchone()
            rate = cfg["rate_per_sec"] * (0.5 if source_state(con, source) == "degraded" else 1)
            tokens = cfg["burst"] if row is None else min(cfg["burst"], row["tokens"] + (now() - row["updated"]) * rate)
            if tokens >= 1:
                con.execute("INSERT OR REPLACE INTO buckets(name, tokens, updated) VALUES (?,?,?)", (source, tokens - 1, now()))
                if cfg.get("daily_units"):
                    con.execute("INSERT INTO usage(source, day, used) VALUES (?,?,?) ON CONFLICT(source, day) DO UPDATE SET used=used+?",
                                (source, day, cost, cost))
                con.execute("COMMIT")
                return True
            con.execute("INSERT OR REPLACE INTO buckets(name, tokens, updated) VALUES (?,?,?)", (source, tokens, now()))
            con.execute("COMMIT")
        except QuotaExhausted:
            raise
        except Exception:
            con.execute("ROLLBACK")
            raise
        if not wait:
            return False
        time.sleep(max(0.05, (1 - tokens) / max(rate, 0.01)))


class QuotaExhausted(Exception):
    pass


# ---------- source health ----------
def source_state(con, source):
    r = con.execute("SELECT state, paused_until FROM sources WHERE name=?", (source,)).fetchone()
    if not r:
        return "up"
    return "down" if r["paused_until"] > now() else r["state"]


def report(con, source, ok, error=None):
    """Health monitor: 3 errors in a row = degraded (half speed), 6 = down (paused 5 min)."""
    con.execute("INSERT OR IGNORE INTO sources(name, updated) VALUES (?,?)", (source, now()))
    if ok:
        con.execute("UPDATE sources SET state='up', errors=0, ok=ok+1, updated=? WHERE name=?", (now(), source))
        return
    r = con.execute("SELECT errors FROM sources WHERE name=?", (source,)).fetchone()
    errors = (r["errors"] if r else 0) + 1
    state = "down" if errors >= 6 else "degraded" if errors >= 3 else "up"
    paused = now() + 300 if errors >= 6 else 0
    con.execute("UPDATE sources SET state=?, errors=?, last_error=?, paused_until=MAX(paused_until, ?), updated=? WHERE name=?",
                (state, errors, str(error)[:300], paused, now(), source))


# ---------- cache ----------
def cache_get(con, kind, key, ttl):
    r = con.execute("SELECT result, ts FROM cache WHERE kind=? AND key=?", (kind, key)).fetchone()
    if r and now() - r["ts"] < ttl:
        return json.loads(r["result"])
    return None


def cache_put(con, kind, key, result):
    con.execute("INSERT OR REPLACE INTO cache(kind, key, result, ts) VALUES (?,?,?,?)",
                (kind, key, json.dumps(result, ensure_ascii=False), now()))


# ---------- status ----------
def status(con, run=None):
    w = "WHERE run=?" if run else ""
    args = (run,) if run else ()
    by = [dict(r) for r in con.execute(f"SELECT run, stage, kind, status, COUNT(*) n FROM jobs {w} GROUP BY run, stage, kind, status", args)]
    totals = {}
    for r in by:
        totals[r["status"]] = totals.get(r["status"], 0) + r["n"]
    workers = [dict(r) for r in con.execute("SELECT * FROM workers ORDER BY id")]
    for x in workers:
        x["alive"] = now() - (x["beat"] or 0) < 30
    sources = []
    for name, cfg in SOURCES.items():
        r = con.execute("SELECT * FROM sources WHERE name=?", (name,)).fetchone()
        used = con.execute("SELECT used FROM usage WHERE source=? AND day=?", (name, time.strftime("%Y-%m-%d", time.gmtime()))).fetchone()
        sources.append({"name": name, "label": cfg.get("label", name), "state": source_state(con, name),
                        "ok": r["ok"] if r else 0, "errors": r["errors"] if r else 0,
                        "last_error": r["last_error"] if r else None,
                        "used_today": used["used"] if used else 0, "daily_units": cfg.get("daily_units")})
    recent = [dict(r) for r in con.execute(
        f"SELECT id, run, stage, kind, key, status, error, finished FROM jobs {w} ORDER BY COALESCE(finished, started, created) DESC LIMIT 25", args)]
    sup = con.execute("SELECT v FROM meta WHERE k='supervisor'").fetchone()
    return {"totals": totals, "by": by, "workers": workers, "sources": sources, "recent": recent,
            "supervisor": json.loads(sup["v"]) if sup else None}
