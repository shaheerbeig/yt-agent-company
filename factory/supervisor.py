"""Supervisor = autoscaler + health monitor.

Every 2 s: count runnable jobs, size the worker pool (min..max), restart dead workers, put their jobs back
in the queue, and post a short summary to the Studio Hub feed every 15 s while there is work.
"""
import json, math, os, subprocess, sys, time

from . import core

sys.path.insert(0, os.path.join(core.ROOT, "tools"))
from hublog import log  # noqa: E402


def spawn(wid):
    return subprocess.Popen([sys.executable, "-m", "factory.worker", wid], cwd=core.ROOT)


def main(min_workers=1, max_workers=6, per_worker=4, once_idle_exit=False):
    con = core.connect()
    procs = {}
    seq = 0
    last_post, last_line = 0, ""
    log("factory", f"Factory started (workers {min_workers}-{max_workers})", status="running", kind="factory")
    try:
        while True:
            # health: drop dead processes, requeue their jobs
            for wid, p in list(procs.items()):
                if p.poll() is not None:
                    procs.pop(wid)
                    con.execute("DELETE FROM workers WHERE id=?", (wid,))
            stale = [r["id"] for r in con.execute("SELECT id FROM workers WHERE beat < ?", (core.now() - 60,))]
            for wid in stale:
                if wid in procs:
                    procs.pop(wid).kill()
                con.execute("DELETE FROM workers WHERE id=?", (wid,))
                log("factory", f"Worker {wid} stopped responding; restarted it", status="error", kind="factory")
            n = core.requeue_orphans(con, set(procs))
            if n:
                log("factory", f"Put {n} unfinished job(s) back in the queue", kind="factory")

            # autoscale
            queued = con.execute("SELECT COUNT(*) FROM jobs WHERE status='queued' AND not_before <= ?", (core.now(),)).fetchone()[0]
            running = con.execute("SELECT COUNT(*) FROM jobs WHERE status='running'").fetchone()[0]
            sick = sum(1 for s in core.SOURCES if core.source_state(con, s) != "up")
            target = max(min_workers, min(max_workers, math.ceil((queued + running) / per_worker)))
            if sick:
                target = max(min_workers, target // 2)
            while len(procs) < target:
                seq += 1; wid = f"w{seq}"; procs[wid] = spawn(wid)
            while len(procs) > target:
                wid = sorted(procs)[-1]
                open(os.path.join(core.ROOT, "ops", f".stop-{wid}"), "w").close()
                procs.pop(wid)
            con.execute("INSERT OR REPLACE INTO meta(k, v) VALUES ('supervisor', ?)", (json.dumps(
                {"pid": os.getpid(), "beat": core.now(), "target": target, "workers": len(procs),
                 "queued": queued, "running": running, "min": min_workers, "max": max_workers}),))

            # hub summary
            t = core.status(con)["totals"]
            later = con.execute("SELECT COUNT(*) FROM jobs WHERE status='queued' AND not_before > ?", (core.now(),)).fetchone()[0]
            line = (f"Factory: {t.get('done', 0)} done, {queued} waiting, {running} running, {t.get('failed', 0)} failed"
                    + (f", {later} retrying later" if later else "") + f" · {len(procs)} workers")
            if (queued or running) and (time.time() - last_post > 15) and line != last_line:
                log("factory", line, status="running", kind="factory"); last_post, last_line = time.time(), line
            if not queued and not running and last_line and "0 waiting, 0 running" not in last_line:
                log("factory", line.replace("Factory:", "Factory idle:"), status="done", kind="factory"); last_line = line + " idle"
                if once_idle_exit:
                    break
            time.sleep(2)
    except KeyboardInterrupt:
        pass
    finally:
        for p in procs.values():
            p.terminate()
        con.execute("DELETE FROM workers")
        log("factory", "Factory stopped", status="done", kind="factory")
