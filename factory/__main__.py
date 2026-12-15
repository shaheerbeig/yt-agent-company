"""Factory command line.

  python -m factory run [--min 1] [--max 6] [--exit-when-idle]   start the engine (supervisor + workers)
  python -m factory add <kind> '<json payload>' [--run R] [--stage S] [--priority P]
  python -m factory add-file jobs.jsonl [--run R] [--stage S]      one {"kind":..,"payload":{..}} per line
  python -m factory status [--run R]                               counts, workers, sources
  python -m factory wait --run R [--timeout 1800]                  block until the run has no queued/running jobs
  python -m factory results --run R [--kind K] [--out file.jsonl]  dump finished results
  python -m factory retry-failed --run R
"""
import argparse, json, sys, time

from . import core


def main():
    ap = argparse.ArgumentParser(prog="factory")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run"); r.add_argument("--min", type=int, default=1); r.add_argument("--max", type=int, default=6)
    r.add_argument("--exit-when-idle", action="store_true")
    a = sub.add_parser("add"); a.add_argument("kind"); a.add_argument("payload")
    f = sub.add_parser("add-file"); f.add_argument("path")
    for p in (a, f):
        p.add_argument("--run", default="default"); p.add_argument("--stage", default="misc"); p.add_argument("--priority", type=int, default=5)
    s = sub.add_parser("status"); s.add_argument("--run")
    w = sub.add_parser("wait"); w.add_argument("--run", required=True); w.add_argument("--timeout", type=int, default=1800)
    o = sub.add_parser("results"); o.add_argument("--run", required=True); o.add_argument("--kind"); o.add_argument("--stage"); o.add_argument("--out")
    rf = sub.add_parser("retry-failed"); rf.add_argument("--run", required=True)
    args = ap.parse_args()
    con = core.connect()

    if args.cmd == "run":
        from .supervisor import main as sup
        sup(args.min, args.max, once_idle_exit=args.exit_when_idle)
    elif args.cmd == "add":
        added = core.enqueue(con, args.kind, json.loads(args.payload), args.run, args.stage, args.priority)
        print("added" if added else "already queued")
    elif args.cmd == "add-file":
        n = dup = 0
        for line in open(args.path, encoding="utf-8"):
            if not line.strip():
                continue
            j = json.loads(line)
            ok = core.enqueue(con, j["kind"], j["payload"], j.get("run", args.run), j.get("stage", args.stage), j.get("priority", args.priority))
            n += ok; dup += not ok
        print(f"added {n} jobs ({dup} duplicates skipped)")
    elif args.cmd == "status":
        st = core.status(con, args.run)
        print(json.dumps({k: st[k] for k in ("totals", "sources", "workers", "supervisor")}, indent=1, default=str))
    elif args.cmd == "wait":
        t0 = time.time()
        while time.time() - t0 < args.timeout:
            left = con.execute("SELECT COUNT(*) FROM jobs WHERE run=? AND status IN ('queued','running')", (args.run,)).fetchone()[0]
            if not left:
                break
            time.sleep(3)
        print(json.dumps(core.status(con, args.run)["totals"]))
    elif args.cmd == "results":
        q, params = "SELECT kind, key, stage, status, result, error FROM jobs WHERE run=?", [args.run]
        if args.kind:
            q += " AND kind=?"; params.append(args.kind)
        if args.stage:
            q += " AND stage=?"; params.append(args.stage)
        out = open(args.out, "w", encoding="utf-8") if args.out else sys.stdout
        n = 0
        for row in con.execute(q, params):
            rec = {"kind": row["kind"], "key": row["key"], "stage": row["stage"], "status": row["status"],
                   "result": json.loads(row["result"]) if row["result"] else None, "error": row["error"]}
            out.write(json.dumps(rec, ensure_ascii=False) + "\n"); n += 1
        if args.out:
            out.close(); print(f"wrote {n} results to {args.out}")
    elif args.cmd == "retry-failed":
        n = con.execute("UPDATE jobs SET status='queued', attempts=0, not_before=0 WHERE run=? AND status='failed'", (args.run,)).rowcount
        print(f"requeued {n}")


if __name__ == "__main__":
    main()
