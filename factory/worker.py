"""A worker process: claim a job, get a permit from the broker, check the cache, run, record, repeat."""
import json, os, sys, time, traceback

from . import core
from .jobs import HANDLERS, TTL, BotCheck, cost_of, source_of


def beat(con, wid, state, job=None, done_inc=0):
    con.execute("INSERT INTO workers(id, pid, state, job_id, job_label, beat, started, done) VALUES (?,?,?,?,?,?,?,0) "
                "ON CONFLICT(id) DO UPDATE SET pid=excluded.pid, state=excluded.state, job_id=excluded.job_id, "
                "job_label=excluded.job_label, beat=excluded.beat, done=done+?",
                (wid, os.getpid(), state, job["id"] if job else None,
                 f"{job['kind']}: {job['key'][:80]}" if job else None, core.now(), core.now(), done_inc))


def run_one(con, wid, job):
    kind, payload = job["kind"], json.loads(job["payload"])
    src = source_of(kind)
    cached = core.cache_get(con, kind, job["key"], TTL.get(kind, 86400))
    if cached is not None:
        core.finish(con, job["id"], cached)
        return "cached"
    core.acquire(con, src, cost_of(kind, payload))
    try:
        result = HANDLERS[kind](payload)
    except BotCheck as e:
        core.report(con, src, False, "YouTube bot check: " + str(e)[:120])
        core.fail(con, job, e, retry_in=120)
        return "failed"
    except core.QuotaExhausted as e:
        core.fail(con, job, e, retry_in=3600)
        return "failed"
    except Exception as e:  # network, parse, etc.
        core.report(con, src, False, e)
        core.fail(con, job, e)
        return "failed"
    core.report(con, src, True)
    core.cache_put(con, kind, job["key"], result)
    core.finish(con, job["id"], result)
    return "done"


def main(wid):
    con = core.connect()
    idle_since = time.time()
    while True:
        if os.path.exists(os.path.join(core.ROOT, "ops", f".stop-{wid}")):
            os.remove(os.path.join(core.ROOT, "ops", f".stop-{wid}"))
            con.execute("DELETE FROM workers WHERE id=?", (wid,))
            return
        job = core.claim(con, wid)
        if not job:
            beat(con, wid, "idle")
            time.sleep(1.0)
            continue
        beat(con, wid, "busy", job)
        try:
            run_one(con, wid, job)
        except Exception:
            core.fail(con, job, traceback.format_exc(limit=2))
        beat(con, wid, "idle", None, done_inc=1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else f"w{os.getpid()}")
