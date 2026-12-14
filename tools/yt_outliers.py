#!/usr/bin/env python3
"""Free YouTube outlier finder (no API key, no credits): reads YouTube directly via yt-dlp.

  python3 tools/yt_outliers.py search "forgotten engineering disasters" -n 20
      -> top search results, each scored against its own channel's median views
  python3 tools/yt_outliers.py channel https://www.youtube.com/@SomeChannel
      -> the channel's last 15 long-form videos with views / channel median

Outlier score = video views / median views of the channel's last 15 long-form videos (the mentor
KB bar is 3x). Views from yt-dlp's list pages are rounded by YouTube (e.g. 7.9M); fine for ratios.
Runs channel lookups in parallel. Results are cached in research/cache/ for 24 h.
Optional: --events appends progress to ops/hub/events.jsonl for the dashboard.
"""
import argparse, concurrent.futures as cf, hashlib, json, os, statistics, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "research", "cache")
LONG_FORM_SECONDS = 8 * 60


def ytdlp(args, timeout=120):
    key = hashlib.sha1(json.dumps(args).encode()).hexdigest()[:16]
    path = os.path.join(CACHE, key + ".json")
    if os.path.exists(path) and time.time() - os.path.getmtime(path) < 86400:
        return json.load(open(path))
    out = subprocess.run(["yt-dlp", "-J", "--flat-playlist", "--no-warnings", *args],
                         capture_output=True, text=True, timeout=timeout)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip()[-300:])
    data = json.loads(out.stdout)
    os.makedirs(CACHE, exist_ok=True)
    json.dump(data, open(path, "w"))
    return data


def channel_stats(url, n=15):
    url = url.rstrip("/")
    if not url.endswith("/videos"):
        url += "/videos"
    d = ytdlp(["--playlist-end", str(n * 2), url])
    vids = [e for e in d.get("entries", []) if e.get("view_count") is not None]
    long_form = [e for e in vids if (e.get("duration") or 0) >= LONG_FORM_SECONDS][:n] or vids[:n]
    views = [e["view_count"] for e in long_form]
    med = statistics.median(views) if views else 0
    return {
        "channel": d.get("channel") or d.get("title"), "url": url[:-7],
        "median_views": med, "videos_sampled": len(views),
        "videos": [{"title": e.get("title"), "views": e["view_count"], "minutes": round((e.get("duration") or 0) / 60, 1),
                    "url": e.get("url"), "outlier": round(e["view_count"] / med, 1) if med else None} for e in long_form],
    }


def search(query, n=20, workers=6):
    d = ytdlp([f"ytsearch{n}:{query}"])
    hits = [e for e in d.get("entries", []) if e.get("channel_url") or e.get("channel_id")]
    chans = {}
    for e in hits:
        chans.setdefault(e.get("channel_url") or f"https://www.youtube.com/channel/{e['channel_id']}", None)
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(channel_stats, u): u for u in chans}
        for f in cf.as_completed(futs):
            try:
                chans[futs[f]] = f.result()
            except Exception as err:  # one bad channel must not sink the run
                chans[futs[f]] = {"error": str(err)}
    rows = []
    for e in hits:
        c = chans.get(e.get("channel_url") or f"https://www.youtube.com/channel/{e.get('channel_id')}") or {}
        med = c.get("median_views") or 0
        v = e.get("view_count") or 0
        rows.append({"title": e.get("title"), "channel": e.get("channel"), "views": v,
                     "minutes": round((e.get("duration") or 0) / 60, 1), "url": e.get("url"),
                     "channel_median": med, "outlier": round(v / med, 1) if med else None})
    long_rows = [r for r in rows if r["minutes"] >= 8]
    big = [r for r in long_rows if (r["outlier"] or 0) >= 3]
    return {"query": query, "results": len(rows), "long_form": len(long_rows),
            "outliers_3x": len(big), "outlier_rate_long_form": round(len(big) / len(long_rows), 2) if long_rows else None,
            "rows": sorted(rows, key=lambda r: -(r["outlier"] or 0))}


def event(msg, status="running"):
    line = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "agent": "yt-tool", "status": status, "msg": msg}
    with open(os.path.join(ROOT, "ops", "hub", "events.jsonl"), "a") as f:
        f.write(json.dumps(line) + "\n")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("-n", type=int, default=20)
    c = sub.add_parser("channel"); c.add_argument("url"); c.add_argument("-n", type=int, default=15)
    ap.add_argument("--events", action="store_true")
    a = ap.parse_args()
    if a.cmd == "search":
        res = search(a.query, a.n)
        if a.events:
            event(f"Searched YouTube for '{a.query}': {res['outliers_3x']} of {res['long_form']} long videos are 3x+ outliers", "done")
    else:
        res = channel_stats(a.url, a.n)
    json.dump(res, sys.stdout, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
