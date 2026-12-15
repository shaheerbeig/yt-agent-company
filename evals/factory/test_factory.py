#!/usr/bin/env python3
"""Factory unit tests (no network): queue dedupe, claim order, concurrency limits, retries, orphans, broker, health, cache.
Run: python evals/factory/test_factory.py"""
import os, sys, tempfile, time
os.environ["FACTORY_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from factory import core, jobs  # noqa: E402

CASES = []
case = lambda f: CASES.append(f) or f


def fresh():
    con = core.connect()
    for t in ("jobs", "buckets", "sources", "usage", "workers", "cache"):
        con.execute(f"DELETE FROM {t}")
    return con


@case
def duplicate_jobs_are_skipped():
    con = fresh()
    a = core.enqueue(con, "autocomplete", {"q": "Dead Car Brands"}, "r")
    b = core.enqueue(con, "autocomplete", {"q": "dead car brands "}, "r")
    return a and not b


@case
def unknown_kind_is_refused():
    try:
        core.enqueue(fresh(), "hack_the_planet", {}, "r"); return False
    except ValueError:
        return True


@case
def claims_by_priority():
    con = fresh()
    core.enqueue(con, "autocomplete", {"q": "low"}, "r", priority=9)
    core.enqueue(con, "autocomplete", {"q": "high"}, "r", priority=1)
    return "high" in core.claim(con, "w1")["key"]


@case
def per_source_concurrency_is_respected():
    con = fresh()
    lim = core.SOURCES["youtube_full"]["max_concurrency"]
    for i in range(lim + 2):
        core.enqueue(con, "yt_video", {"id": f"v{i}"}, "r")
    got = [core.claim(con, f"w{i}") for i in range(lim + 2)]
    return sum(1 for g in got if g) == lim


@case
def failed_job_retries_then_fails():
    con = fresh()
    core.enqueue(con, "autocomplete", {"q": "x"}, "r", max_attempts=2)
    j = core.claim(con, "w"); core.fail(con, j, "boom", retry_in=0)
    j = core.claim(con, "w"); core.fail(con, j, "boom", retry_in=0)
    return con.execute("SELECT status FROM jobs").fetchone()[0] == "failed"


@case
def orphaned_jobs_go_back_to_queue():
    con = fresh()
    core.enqueue(con, "autocomplete", {"q": "x"}, "r")
    core.claim(con, "dead-worker")
    n = core.requeue_orphans(con, {"alive"})
    return n == 1 and con.execute("SELECT status FROM jobs").fetchone()[0] == "queued"


@case
def broker_rate_limits():
    con = fresh()
    burst = core.SOURCES["autocomplete"]["burst"]
    got = [core.acquire(con, "autocomplete", wait=False) for _ in range(burst + 3)]
    return got.count(True) == burst


@case
def daily_quota_stops_api():
    con = fresh()
    con.execute("INSERT INTO usage(source, day, used) VALUES ('yt_api', ?, 8950)", (time.strftime("%Y-%m-%d", time.gmtime()),))
    try:
        core.acquire(con, "yt_api", cost=100, wait=False); return False
    except core.QuotaExhausted:
        return True


@case
def health_degrades_then_pauses_source():
    con = fresh()
    for _ in range(3):
        core.report(con, "youtube", False, "err")
    d = core.source_state(con, "youtube")
    for _ in range(3):
        core.report(con, "youtube", False, "err")
    down = core.source_state(con, "youtube")
    core.enqueue(con, "yt_search", {"q": "a"}, "r")
    blocked = core.claim(con, "w") is None
    return d == "degraded" and down == "down" and blocked


@case
def cache_hit_and_expiry():
    con = fresh()
    core.cache_put(con, "autocomplete", "k", {"x": 1})
    return core.cache_get(con, "autocomplete", "k", 60) == {"x": 1} and core.cache_get(con, "autocomplete", "k", -1) is None


if __name__ == "__main__":
    bad = 0
    for f in CASES:
        try:
            ok = f()
        except Exception as e:
            ok = False; print("  error:", e)
        bad += not ok
        print(("PASS " if ok else "FAIL ") + f.__name__)
    print(f"\n{len(CASES) - bad}/{len(CASES)} passed")
    sys.exit(1 if bad else 0)
