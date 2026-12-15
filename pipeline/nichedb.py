"""The niche database: research/niche/niches.db. One row per niche, plus its sub-niches, angles, formats, topics
and risks, loaded from the deep-dive dossiers (research/niche/dossiers/<id>.json). Kept apart from the Factory
database, so wiping the Factory never loses research.
"""
import json, os, sqlite3, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.environ.get("NICHE_DB", os.path.join(ROOT, "research", "niche", "niches.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS niches(id TEXT PRIMARY KEY, name TEXT, category TEXT, scan_score REAL, potential REAL,
  verdict TEXT, search_score REAL, engagement_score REAL, competition_score REAL, best_subniche TEXT,
  best_angle TEXT, best_format TEXT, summary TEXT, dossier TEXT, updated REAL);
CREATE TABLE IF NOT EXISTS subniches(niche_id TEXT, name TEXT, search_phrase TEXT, demand REAL, engagement REAL,
  competition REAL, score REAL, evidence TEXT);
CREATE TABLE IF NOT EXISTS angles(niche_id TEXT, subniche TEXT, angle TEXT, why_it_works TEXT, example_title TEXT,
  example_url TEXT, ratio REAL);
CREATE TABLE IF NOT EXISTS formats(niche_id TEXT, format TEXT, length_min TEXT, visual_style TEXT, evidence TEXT);
CREATE TABLE IF NOT EXISTS topics(niche_id TEXT, subniche TEXT, title TEXT, angle TEXT, search_phrase TEXT,
  evidence_url TEXT);
CREATE TABLE IF NOT EXISTS risks(niche_id TEXT, risk TEXT, severity TEXT);
"""
CHILD = {"subniches": ["name", "search_phrase", "demand", "engagement", "competition", "score", "evidence"],
         "angles": ["subniche", "angle", "why_it_works", "example_title", "example_url", "ratio"],
         "formats": ["format", "length_min", "visual_style", "evidence"],
         "topics": ["subniche", "title", "angle", "search_phrase", "evidence_url"],
         "risks": ["risk", "severity"]}
REQUIRED = ["id", "name", "verdict", "potential", "summary", "must_haves", "subniches", "angles", "formats", "topics",
            "risks", "best"]
VERDICTS = {"strong", "maybe", "weak", "reject"}


def connect():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    con = sqlite3.connect(DB, timeout=30)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def check(d):
    """Return a list of problems with a dossier JSON (empty = fine)."""
    probs = [f"missing key: {k}" for k in REQUIRED if k not in d]
    if probs:
        return probs
    if d["verdict"] not in VERDICTS:
        probs.append(f"verdict must be one of {sorted(VERDICTS)}")
    if not isinstance(d["potential"], (int, float)) or not 0 <= d["potential"] <= 100:
        probs.append("potential must be a number 0-100")
    for k in ("search", "engagement", "competition"):
        if not isinstance(d["must_haves"].get(k), dict) or "score" not in d["must_haves"][k] or not d["must_haves"][k].get("evidence"):
            probs.append(f"must_haves.{k} needs a score and evidence")
    if len(d["subniches"]) < 5:
        probs.append("need at least 5 sub-niches")
    if len(d["angles"]) < 5:
        probs.append("need at least 5 angles")
    if len(d["topics"]) < 30:
        probs.append("need at least 30 topics")
    for k in ("subniche", "angle", "format"):
        if not d["best"].get(k):
            probs.append(f"best.{k} missing")
    return probs


def store(d, scan_score=None, category=None, dossier_path=None):
    con = connect()
    mh = d["must_haves"]
    with con:
        con.execute("DELETE FROM niches WHERE id=?", (d["id"],))
        for t in CHILD:
            con.execute(f"DELETE FROM {t} WHERE niche_id=?", (d["id"],))
        con.execute("INSERT INTO niches VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            d["id"], d["name"], category or d.get("category"), scan_score, d["potential"], d["verdict"],
            mh["search"]["score"], mh["engagement"]["score"], mh["competition"]["score"], d["best"]["subniche"],
            d["best"]["angle"], d["best"]["format"], d["summary"], dossier_path, time.time()))
        for t, cols in CHILD.items():
            for row in d.get(t, []):
                con.execute(f"INSERT INTO {t}(niche_id,{','.join(cols)}) VALUES ({','.join('?' * (len(cols) + 1))})",
                            [d["id"]] + [row.get(c) if not isinstance(row.get(c), (dict, list)) else json.dumps(row.get(c)) for c in cols])
    con.close()


def all_niches():
    if not os.path.exists(DB):
        return []
    con = connect()
    rows = [dict(r) for r in con.execute("SELECT * FROM niches ORDER BY potential DESC")]
    for r in rows:
        r["n_topics"] = con.execute("SELECT COUNT(*) FROM topics WHERE niche_id=?", (r["id"],)).fetchone()[0]
        r["n_subniches"] = con.execute("SELECT COUNT(*) FROM subniches WHERE niche_id=?", (r["id"],)).fetchone()[0]
        top = con.execute("SELECT risk FROM risks WHERE niche_id=? ORDER BY CASE severity WHEN 'fatal' THEN 0 "
                          "WHEN 'serious' THEN 1 ELSE 2 END LIMIT 1", (r["id"],)).fetchone()
        r["top_risk"] = top[0] if top else None
    con.close()
    return rows
