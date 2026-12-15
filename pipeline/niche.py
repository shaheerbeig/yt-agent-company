#!/usr/bin/env python3
"""Niche pipeline glue: turns agent output into Factory jobs, and Factory results into scores and data packs.

  python pipeline/niche.py discover    # 01-universe.json -> autocomplete + search jobs      (stage: discovery)
  python pipeline/niche.py channels    # every channel seen in search -> channel stats jobs (stage: channels)
  python pipeline/niche.py score       # -> 02-scores.json + 02-scores.md (all niches ranked, with metrics)
  python pipeline/niche.py deep        # 02-top20.json -> channel age + video detail jobs   (stage: deep)
  python pipeline/niche.py packs       # -> 03-packs/<id>.json (everything an analyst needs, compact)

Files live in research/niche/. Factory run name: env NICHE_RUN or "niche".
Run the Factory alongside: `python -m factory run` (or add --exit-when-idle).
"""
import datetime as dt, json, os, statistics, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from factory import core  # noqa: E402
from hublog import log  # noqa: E402

DIR = os.path.join(ROOT, "research", "niche")
RUN = os.environ.get("NICHE_RUN", "niche")
SMALL = 20000          # channel median views below this = "small channel"
OUTLIER = 3.0          # mentor KB bar
BIG = 200000           # channel median views above this = "big channel"


def p(*a):
    return os.path.join(DIR, *a)


def load(name, default=None):
    try:
        return json.load(open(p(name), encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        if default is not None:
            return default
        sys.exit(f"missing {p(name)}")


def results(con, kind):
    out = {}
    for r in con.execute("SELECT key, result FROM jobs WHERE run=? AND kind=? AND status='done'", (RUN, kind)):
        out[r["key"]] = json.loads(r["result"])
    return out


def discover():
    con = core.connect()
    uni = load("01-universe.json")
    n = 0
    for niche in uni:
        for q in niche.get("seed_queries", [])[:4]:
            n += core.enqueue(con, "autocomplete", {"q": q}, RUN, "discovery", 3)
            n += core.enqueue(con, "yt_search", {"q": q, "n": 20}, RUN, "discovery", 4)
    log("niche-discovery", f"Queued {n} discovery jobs for {len(uni)} niches", kind="step")
    print(f"queued {n} jobs for {len(uni)} niches (run={RUN})")


def channels():
    con = core.connect()
    seen = set()
    for res in results(con, "yt_search").values():
        for r in res.get("results", []):
            if r.get("channel_url"):
                seen.add(r["channel_url"].rstrip("/"))
    n = sum(core.enqueue(con, "yt_channel", {"url": u, "n": 30}, RUN, "channels", 5) for u in sorted(seen))
    log("niche-validator", f"Queued {n} channel checks ({len(seen)} channels found in search)", kind="step")
    print(f"queued {n} channel jobs ({len(seen)} unique channels)")


def pct_rank(values):
    """Percentile rank (0-1) for each value; None stays None."""
    vals = sorted(v for v in values if v is not None)
    if not vals:
        return [None] * len(values)
    out = []
    for v in values:
        if v is None:
            out.append(None)
        else:
            below = sum(1 for x in vals if x < v); same = sum(1 for x in vals if x == v)
            out.append((below + 0.5 * same) / len(vals))
    return out


def metrics_for(niche, ac, search, chans, ages=None):
    seeds = niche.get("seed_queries", [])[:4]
    sugg = [len(ac.get(f"{q.strip().lower()}|", {}).get("suggestions", [])) for q in seeds if f"{q.strip().lower()}|" in ac]
    vids = {}
    for q in seeds:
        for r in search.get(f"{q.strip().lower()}|20", {}).get("results", []):
            if r.get("id") and r.get("views") is not None:
                vids[r["id"]] = r
    rows = list(vids.values())
    longf = [r for r in rows if (r.get("minutes") or 0) >= 8]
    ratios, chan_meds, by_chan_views = [], {}, {}
    breakouts = set(); new_wins = set()
    today = dt.date.today()
    for r in longf:
        c = chans.get((r.get("channel_url") or "").rstrip("/").lower())
        med = c.get("median_views") if c else None
        by_chan_views[r.get("channel")] = by_chan_views.get(r.get("channel"), 0) + (r["views"] or 0)
        if med:
            chan_meds[r.get("channel")] = med
            ratio = r["views"] / med
            ratios.append(ratio)
            if med < SMALL and ratio >= OUTLIER:
                breakouts.add(r.get("channel"))
                age = (ages or {}).get((r.get("channel_url") or "").rstrip("/").lower())
                if age and age.get("first_upload"):
                    d = dt.datetime.strptime(age["first_upload"], "%Y%m%d").date()
                    if (today - d).days <= 365:
                        new_wins.add(r.get("channel"))
    total = sum(by_chan_views.values()) or 0
    top3 = sum(sorted(by_chan_views.values(), reverse=True)[:3]) if total else 0
    big_views = sum(v for ch, v in by_chan_views.items() if chan_meds.get(ch, 0) >= BIG)
    return {
        "results": len(rows), "long_form": len(longf),
        "long_form_share": round(len(longf) / len(rows), 2) if rows else None,
        "autocomplete_avg": round(statistics.mean(sugg), 1) if sugg else None,
        "median_views_long": int(statistics.median([r["views"] for r in longf])) if longf else None,
        "outlier_rate": round(sum(1 for x in ratios if x >= OUTLIER) / len(ratios), 2) if ratios else None,
        "median_ratio": round(statistics.median(ratios), 2) if ratios else None,
        "small_breakouts": len(breakouts), "breakout_channels": sorted(c for c in breakouts if c)[:12],
        "new_channel_wins": len(new_wins) if ages is not None else None,
        "top3_share": round(top3 / total, 2) if total else None,
        "big_channel_share": round(big_views / total, 2) if total else None,
        "channels_measured": len(chan_meds),
    }


def score():
    con = core.connect()
    uni = load("01-universe.json")
    ac, search = results(con, "autocomplete"), results(con, "yt_search")
    chans = {k: v for k, v in results(con, "yt_channel").items()}
    ages = results(con, "yt_channel_age") or None
    rows = []
    for n in uni:
        m = metrics_for(n, ac, search, chans, ages)
        rows.append({"id": n["id"], "name": n["name"], "category": n.get("category"), "fit": n.get("fit"), **m})
    # percentile-based score out of 100 (weights from ARCHITECTURE.md)
    def col(k):
        return [r.get(k) for r in rows]
    ranks = {k: pct_rank(col(k)) for k in ("autocomplete_avg", "median_views_long", "median_ratio", "outlier_rate",
                                            "small_breakouts", "new_channel_wins")}
    sat = pct_rank([None if r["top3_share"] is None else -r["top3_share"] for r in rows])
    big = pct_rank([None if r["big_channel_share"] is None else -r["big_channel_share"] for r in rows])
    for i, r in enumerate(rows):
        parts = {
            "demand": (20, avg(ranks["autocomplete_avg"][i], ranks["median_views_long"][i])),
            "engagement": (20, avg(ranks["median_ratio"][i], ranks["outlier_rate"][i])),
            "breakouts": (20, ranks["small_breakouts"][i]),
            "unsaturated": (15, avg(sat[i], big[i])),
            "new_channels": (15, ranks["new_channel_wins"][i]),
            "fit": (10, (r["fit"] - 1) / 4 if isinstance(r.get("fit"), (int, float)) else None),
        }
        got = {k: v for k, (w, v) in parts.items() if v is not None}
        wsum = sum(parts[k][0] for k in got)
        r["score"] = round(sum(parts[k][0] * got[k] for k in got) / wsum * 100, 1) if wsum else 0
        r["score_parts"] = {k: round(v, 2) for k, v in got.items()}
        r["data_ok"] = r["long_form"] >= 5 and r["channels_measured"] >= 5
    rows.sort(key=lambda r: (-r["data_ok"], -r["score"]))
    json.dump(rows, open(p("02-scores.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(p("02-scores.md"), "w", encoding="utf-8") as f:
        f.write(f"# Niche scores ({len(rows)} niches, {dt.date.today()})\n\nMeasured by the Factory from live YouTube data. "
                "Score /100 = percentile ranks: demand 20, engagement 20, small-channel breakouts 20, unsaturated 15, "
                "new-channel wins 15 (only once deep data exists; otherwise weights renormalise), fit 10.\n\n"
                "| # | Niche | Score | Small breakouts | Outlier rate | Median ratio | Top-3 share | Big-ch. share | Autocomplete | Long-form |\n|---|---|---|---|---|---|---|---|---|---|\n")
        for i, r in enumerate(rows, 1):
            f.write(f"| {i} | {r['name']}{'' if r['data_ok'] else ' (thin data)'} | {r['score']} | {r['small_breakouts']} | {r['outlier_rate']} | "
                    f"{r['median_ratio']} | {r['top3_share']} | {r['big_channel_share']} | {r['autocomplete_avg']} | {r['long_form']} |\n")
    log("niche-validator", f"Scored {len(rows)} niches; #1 {rows[0]['name']} ({rows[0]['score']})" if rows else "No niches to score", kind="step", status="done")
    print(f"scored {len(rows)} niches -> research/niche/02-scores.md")


def avg(*xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def deep():
    """For the top-20 niches: age of every breakout channel + full stats of the top outlier videos."""
    con = core.connect()
    top = load("02-top20.json")
    ids = {t["id"] if isinstance(t, dict) else t for t in top}
    uni = {n["id"]: n for n in load("01-universe.json")}
    search, chans = results(con, "yt_search"), results(con, "yt_channel")
    n = 0
    for nid in ids:
        niche = uni.get(nid)
        if not niche:
            continue
        cand = []
        for q in niche.get("seed_queries", [])[:4]:
            for r in search.get(f"{q.strip().lower()}|20", {}).get("results", []):
                c = chans.get((r.get("channel_url") or "").rstrip("/").lower())
                if c and c.get("median_views") and (r.get("minutes") or 0) >= 8 and r.get("views"):
                    cand.append((r["views"] / c["median_views"], r, c))
        cand.sort(key=lambda x: -x[0])
        seen = set()
        for ratio, r, c in cand[:12]:
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            n += core.enqueue(con, "yt_video", {"id": r["id"]}, RUN, "deep", 4)
            n += core.enqueue(con, "yt_channel_age", {"url": r["channel_url"].rstrip("/")}, RUN, "deep", 4)
    log("niche-validator", f"Queued {n} deep checks (video stats, channel ages) for {len(ids)} niches", kind="step")
    print(f"queued {n} deep jobs for {len(ids)} niches")


def packs():
    con = core.connect()
    top = load("02-top20.json")
    uni = {n["id"]: n for n in load("01-universe.json")}
    scores = {r["id"]: r for r in load("02-scores.json")}
    search, chans = results(con, "yt_search"), results(con, "yt_channel")
    vids, ages = results(con, "yt_video"), results(con, "yt_channel_age")
    os.makedirs(p("03-packs"), exist_ok=True)
    for t in top:
        nid = t["id"] if isinstance(t, dict) else t
        niche = uni.get(nid, {"id": nid, "name": nid, "seed_queries": []})
        outl = {}
        for q in niche.get("seed_queries", [])[:4]:
            for r in search.get(f"{q.strip().lower()}|20", {}).get("results", []):
                c = chans.get((r.get("channel_url") or "").rstrip("/").lower())
                if not (c and c.get("median_views") and r.get("views")):
                    continue
                v = vids.get(r["id"], {})
                a = ages.get(r["channel_url"].rstrip("/").lower(), {})
                outl[r["id"]] = {"title": r["title"], "url": f"https://www.youtube.com/watch?v={r['id']}", "channel": r["channel"],
                                 "channel_url": r["channel_url"], "views": r["views"], "minutes": r["minutes"],
                                 "channel_median": c["median_views"], "ratio": round(r["views"] / c["median_views"], 1),
                                 "likes": v.get("likes"), "comments": v.get("comments"), "uploaded": v.get("upload_date"),
                                 "subs": v.get("subs") or c.get("subs"), "channel_first_upload": a.get("first_upload"),
                                 "chapters": v.get("chapters"), "tags": v.get("tags")}
        best = sorted(outl.values(), key=lambda x: -x["ratio"])[:15]
        for b in best:
            if b["likes"] is not None and b["views"]:
                b["likes_per_1k"] = round(b["likes"] / b["views"] * 1000, 1)
            if b["comments"] is not None and b["views"]:
                b["comments_per_1k"] = round(b["comments"] / b["views"] * 1000, 2)
        sugg = sorted({s for q in niche.get("seed_queries", [])[:4]
                       for s in results(con, "autocomplete").get(f"{q.strip().lower()}|", {}).get("suggestions", [])})
        pack = {"niche": niche, "metrics": scores.get(nid), "validator_note": t.get("why") if isinstance(t, dict) else None,
                "top_outliers": best, "search_suggestions": sugg[:40]}
        json.dump(pack, open(p("03-packs", f"{nid}.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    log("angle-analyst", f"Built {len(top)} data packs for the angle analysts", kind="step", status="done")
    print(f"wrote {len(top)} packs -> research/niche/03-packs/")


if __name__ == "__main__":
    os.makedirs(DIR, exist_ok=True)
    cmds = {"discover": discover, "channels": channels, "score": score, "deep": deep, "packs": packs}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    cmds[sys.argv[1]]()
