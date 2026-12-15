#!/usr/bin/env python3
"""Niche pipeline glue: turns agent output into Factory jobs, and Factory results into scores and data packs.

  python pipeline/niche.py discover    # 01-universe.json -> autocomplete + search jobs      (stage: discovery)
  python pipeline/niche.py channels    # every channel seen in search -> channel stats jobs (stage: channels)
  python pipeline/niche.py score       # -> 02-scores.json + 02-scores.md (all niches ranked, with metrics)
  python pipeline/niche.py deep        # 02-top20.json -> channel age + video detail jobs   (stage: deep)
  python pipeline/niche.py packs       # (old v2 path) 02-top20.json -> 03-packs/<id>.json

Deep dive (v3: every niche gets a 360-degree look):
  python pipeline/niche.py deepdive-list [--min-score 0]   # -> 03-deepdive-list.json (which niches to dig, in order)
  python pipeline/niche.py drill-all [ids...]   # Factory digs every niche in the list: A-Z autocomplete, sub-niche
                                                # searches, channels, outlier videos, channel ages. Blocks until done.
  python pipeline/niche.py drill-status         # how far each niche has got
  python pipeline/niche.py pack <id>            # -> packs/<id>.json: everything the deep-dive agent needs, compact
  python pipeline/niche.py store <id>           # dossiers/<id>.json -> niches.db (checks it first)
  python pipeline/niche.py board                # niches.db -> 05-board.md / .json: every dossier ranked

Files live in research/niche/. Factory run name: env NICHE_RUN or "niche".
Run the Factory alongside: `python -m factory run` (or add --exit-when-idle).
"""
import datetime as dt, json, os, statistics, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from factory import core  # noqa: E402
from hublog import log  # noqa: E402

DIR = os.path.join(ROOT, "research", "niche")
RUN = os.environ.get("NICHE_RUN", "niche")
SMALL = 20000          # channel median views below this = "small channel"
OUTLIER = 3.0          # mentor KB bar
BIG = 200000           # channel median views above this = "big channel"
SMALL_SUBS = 100000    # ...and a "small channel" must also have under this many subscribers (where known)


def subs_of(url, chans, ages=None):
    """Subscriber count from the channel list job, else from the About page (e.g. "10.5K")."""
    k = (url or "").rstrip("/").lower()
    n = (chans.get(k) or {}).get("subs")
    if n:
        return n
    t = ((ages or {}).get(k) or {}).get("subs_text")
    if not t:
        return None
    mult = {"K": 1e3, "M": 1e6, "B": 1e9}.get(t[-1].upper(), 1)
    try:
        return int(float(t.rstrip("KMBkmb").replace(",", "")) * mult)
    except ValueError:
        return None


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
    return metrics_for_queries(niche.get("seed_queries", [])[:4], ac, search, chans, ages)


def metrics_for_queries(seeds, ac, search, chans, ages=None):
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
        if med and med >= MIN_MEDIAN:
            chan_meds[r.get("channel")] = med
            ratio = r["views"] / med
            ratios.append(ratio)
            if med < SMALL and ratio >= OUTLIER and (subs_of(r.get("channel_url"), chans, ages) or 0) < SMALL_SUBS:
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


# ---------------------------------------------------------------- v3: 360-degree deep dive per niche
import time  # noqa: E402
import nichedb  # noqa: E402

LETTERS = "abcdefghijklmnopqrstuvwxyz"
PREFIXES = ["why ", "how ", "the rise and fall of ", "what happened to ", "history of ", "the truth about ",
            "biggest ", "the dark side of "]
SUFFIXES = [" documentary", " explained", " story", " vs"]
JUNK = ("shorts", "song", "lyrics", "trailer", "reaction", "full movie", "asmr", "meme", "tiktok", "live stream",
        "remix", "karaoke", "roblox", "minecraft", "fortnite", "board game", "juego", "movie scene", "scene",
        "game how to play", "card game", "instrumental", "beat", "music", "audiobook", "podcast clip", "cartoon", "for kids", "kids", "anime", "edit", "status")
NON_ENGLISH = ("hindi", "urdu", "telugu", "tamil", "malayalam", "kannada", "marathi", "bangla", "bengali", "punjabi",
               "gujarati", "tagalog", "filipino", "indonesia", "bahasa", "español", "espanol", "en español", "portugues",
               "português", "francais", "français", "deutsch", "arabic", "عربي", "türkçe", "turkce", "nepali", "sinhala",
               "swahili", "yoruba", "hausa", "vietnam", "tiếng", "russian", "на русском", "italiano", "polski")
MIN_MEDIAN = 500       # channels whose videos usually get fewer views are too tiny for a meaningful outlier ratio
SUBQUERIES = 18        # searched sub-niche phrases per niche (plus its seed queries)
MAX_CHANNELS = 80      # channels measured per niche
DEEP_VIDEOS = 15       # outlier videos read in full per niche
DEEP_CHANNELS = 25     # breakout channels whose age we check per niche


def ac_key(q):
    return f"{q.strip().lower()}|"


def s_key(q, n=20):
    return f"{q.strip().lower()}|{n}"


def norm_url(u):
    return (u or "").rstrip("/").lower()


def stems_of(niche):
    st = niche.get("drill_stems") or niche.get("seed_queries", [])[:2]
    return [x.strip().lower() for x in st[:3] if x and x.strip()]


def expansions(stem):
    out = [stem] + [f"{stem} {c}" for c in LETTERS] + [pf + stem for pf in PREFIXES] + [stem + sf for sf in SUFFIXES]
    return list(dict.fromkeys(out))


def settled(con, kind, keys):
    keys = sorted(set(keys))
    if not keys:
        return True
    done = 0
    for i in range(0, len(keys), 400):
        part = keys[i:i + 400]
        done += con.execute(f"SELECT COUNT(*) FROM jobs WHERE run=? AND kind=? AND status IN ('done','failed') AND key IN "
                            f"({','.join('?' * len(part))})", (RUN, kind, *part)).fetchone()[0]
    return done >= len(keys)


def suggestion_scores(niche, ac):
    """Every YouTube suggestion seen while expanding the niche's stems, scored by how high YouTube ranked it
    (YouTube lists the most-searched completion first) and how often it came back."""
    sc = {}
    for st in stems_of(niche):
        for q in expansions(st):
            for pos, sg in enumerate(ac.get(ac_key(q), {}).get("suggestions", [])):
                s2 = " ".join(sg.strip().lower().split())
                words = set(s2.split())
                if s2 and not any((j in words) if " " not in j else (j in s2) for j in JUNK + NON_ENGLISH) \
                        and all(ord(ch) < 0x250 for ch in s2):
                    sc[s2] = sc.get(s2, 0) + (10 - min(pos, 9))
    return sc


def pick_subqueries(niche, ac):
    sc = suggestion_scores(niche, ac)
    stems = set(stems_of(niche)) | {q.strip().lower() for q in niche.get("seed_queries", [])}
    chosen = []
    for phrase, _ in sorted(sc.items(), key=lambda kv: (-kv[1], kv[0])):
        if phrase in stems or len(phrase.split()) < 2:
            continue
        toks = set(phrase.split())
        if any(len(toks & set(c.split())) / len(toks | set(c.split())) >= 0.6 for c in chosen):
            continue
        chosen.append(phrase)
        if len(chosen) >= SUBQUERIES:
            break
    return chosen


def niche_queries(niche, ac):
    return list(dict.fromkeys([q.strip().lower() for q in niche.get("seed_queries", [])[:4]] + pick_subqueries(niche, ac)))


def niche_videos(niche, ac, search, chans):
    """Long-form videos found for the niche, with ratio to their channel's median where known."""
    vids = {}
    for q in niche_queries(niche, ac):
        for r in search.get(s_key(q), {}).get("results", []):
            if not r.get("id") or r.get("views") is None or (r.get("minutes") or 0) < 8:
                continue
            c = chans.get(norm_url(r.get("channel_url")))
            v = vids.setdefault(r["id"], {**r, "queries": []})
            v["queries"].append(q)
            if c and (c.get("median_views") or 0) >= MIN_MEDIAN:
                v["channel_median"] = c["median_views"]; v["subs"] = c.get("subs")
                v["ratio"] = round(r["views"] / c["median_views"], 1)
    return list(vids.values())


def drill_step(con, niche, ac, search, chans):
    """Queue whatever this niche needs next. Returns the phase it is in ('complete' when all data is in)."""
    nid = niche["id"]
    a_keys = []
    for st in stems_of(niche):
        for q in expansions(st):
            core.enqueue(con, "autocomplete", {"q": q}, RUN, "drill", 3)
            a_keys.append(ac_key(q))
    if not settled(con, "autocomplete", a_keys):
        return "1/4 searches people type (A-Z)"
    qs = niche_queries(niche, ac)
    for q in qs:
        core.enqueue(con, "yt_search", {"q": q, "n": 20}, RUN, "drill", 4)
    if not settled(con, "yt_search", [s_key(q) for q in qs]):
        return "2/4 sub-niche searches"
    best = {}
    for q in qs:
        for r in search.get(s_key(q), {}).get("results", []):
            if r.get("channel_url") and (r.get("minutes") or 0) >= 8 and r.get("views"):
                u = r["channel_url"].rstrip("/")
                best[u] = max(best.get(u, 0), r["views"])
    ch = [u for u, _ in sorted(best.items(), key=lambda kv: -kv[1])[:MAX_CHANNELS]]
    for u in ch:
        core.enqueue(con, "yt_channel", {"url": u, "n": 30}, RUN, "drill", 5)
    if not settled(con, "yt_channel", [norm_url(u) for u in ch]):
        return "3/4 channel sizes"
    vids = sorted((v for v in niche_videos(niche, ac, search, chans) if v.get("ratio")), key=lambda v: -v["ratio"])
    top = [v for v in vids if v["ratio"] >= 2][:DEEP_VIDEOS]
    ages = list(dict.fromkeys(v["channel_url"].rstrip("/") for v in vids if v["ratio"] >= OUTLIER and v.get("channel_url")))[:DEEP_CHANNELS]
    for v in top:
        core.enqueue(con, "yt_video", {"id": v["id"]}, RUN, "drill", 6)
    for u in ages:
        core.enqueue(con, "yt_channel_age", {"url": u}, RUN, "drill", 6)
    if not (settled(con, "yt_video", [v["id"] for v in top]) and settled(con, "yt_channel_age", [norm_url(u) for u in ages])):
        return "4/4 outlier videos + channel ages"
    return "complete"


def deepdive_list():
    """Which niches get a deep dive: every niche with enough data, best scan score first."""
    min_score = float(sys.argv[sys.argv.index("--min-score") + 1]) if "--min-score" in sys.argv else 0
    uni = {n["id"]: n for n in load("01-universe.json")}
    rows = [r for r in load("02-scores.json") if r.get("data_ok") and r["score"] >= min_score
            and uni.get(r["id"], {}).get("policy_flag") != "kids-risk"]
    out = [{"id": r["id"], "name": r["name"], "scan_score": r["score"]} for r in rows]
    json.dump(out, open(p("03-deepdive-list.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    log("product-owner", f"{len(out)} niches will get a 360° deep dive (of {len(uni)} scanned)", kind="step")
    print(f"{len(out)} niches -> research/niche/03-deepdive-list.json")


def _ids():
    ids = [a for a in sys.argv[2:] if not a.startswith("--")]
    return ids or [x["id"] for x in load("03-deepdive-list.json")]


def drill_status(quiet=False):
    con = core.connect()
    uni = {n["id"]: n for n in load("01-universe.json")}
    ac, search, chans = results(con, "autocomplete"), results(con, "yt_search"), results(con, "yt_channel")
    st = {nid: drill_step(con, uni[nid], ac, search, chans) for nid in _ids() if nid in uni}
    json.dump(st, open(p("03-drill-status.json"), "w", encoding="utf-8"), indent=1)
    if not quiet:
        for nid, ph in st.items():
            print(f"{ph:38} {nid}")
    return st


def drill_all():
    """Keep feeding the Factory until every listed niche has its full data. Uses no Claude tokens."""
    last_warn = 0
    for _ in range(40):
        st = drill_status(quiet=True)
        done = sum(1 for v in st.values() if v == "complete")
        by = {}
        for v in st.values():
            by[v] = by.get(v, 0) + 1
        msg = f"Deep data: {done}/{len(st)} niches complete · " + " · ".join(f"{n} at {k}" for k, n in sorted(by.items()) if k != "complete")
        log("factory", msg.rstrip(" ·"), kind="step", status="done" if done == len(st) else "running")
        print(msg, flush=True)
        if done == len(st):
            return
        con = core.connect()
        while con.execute("SELECT COUNT(*) FROM jobs WHERE run=? AND status IN ('queued','running')", (RUN,)).fetchone()[0]:
            alive = con.execute("SELECT COUNT(*) FROM workers WHERE beat > ?", (core.now() - 30,)).fetchone()[0]
            if not alive and time.time() - last_warn > 60:
                last_warn = time.time()
                print("Factory is not running: start it with  python -m factory run", flush=True)
                log("factory", "Waiting: the Factory isn't running. Start it with: python -m factory run", kind="step", status="blocked")
            time.sleep(5)
        con.close()
    print("stopped after 40 rounds; run drill-status to see what is missing")


def pack():
    nid = sys.argv[2]
    con = core.connect()
    uni = {n["id"]: n for n in load("01-universe.json")}
    niche = uni[nid]
    ac, search, chans = results(con, "autocomplete"), results(con, "yt_search"), results(con, "yt_channel")
    vdet, ages = results(con, "yt_video"), results(con, "yt_channel_age")
    today = dt.date.today()
    sc = suggestion_scores(niche, ac)
    qs = niche_queries(niche, ac)

    def age_days(url):
        a = ages.get(norm_url(url), {})
        try:
            return (today - dt.datetime.strptime(a["first_upload"], "%Y%m%d").date()).days
        except (KeyError, TypeError, ValueError):
            return None

    query_table = []
    for q in qs:
        m = metrics_for_queries([q], ac, search, chans, ages)
        rows = sorted((r for r in search.get(s_key(q), {}).get("results", []) if (r.get("minutes") or 0) >= 8 and r.get("views")),
                      key=lambda r: -r["views"])
        tops = []
        for r in rows[:3]:
            c = chans.get(norm_url(r.get("channel_url")), {})
            tops.append(f"{r['title']} | {r['views']:,} views | {r.get('channel')}"
                        + (f" | {r['views'] / c['median_views']:.1f}x" if c.get("median_views") else ""))
        query_table.append({"phrase": q, "suggest_score": sc.get(q), **{k: m[k] for k in (
            "long_form", "median_views_long", "outlier_rate", "median_ratio", "small_breakouts", "top3_share",
            "big_channel_share")}, "top_videos": tops})
    vids = sorted((v for v in niche_videos(niche, ac, search, chans) if v.get("ratio")), key=lambda v: -v["ratio"])
    outliers = []
    for v in vids[:40]:
        d = vdet.get(v["id"], {})
        o = {"title": v["title"], "url": f"https://www.youtube.com/watch?v={v['id']}", "channel": v.get("channel"),
             "views": v["views"], "minutes": v.get("minutes"), "channel_median": v.get("channel_median"),
             "subs": d.get("subs") or subs_of(v.get("channel_url"), chans, ages), "ratio": v["ratio"], "found_by": v["queries"][:3]}
        if d:
            o.update({"uploaded": d.get("upload_date"), "chapters": (d.get("chapters") or [])[:12]})
            if d.get("likes") is not None and v["views"]:
                o["likes_per_1k"] = round(d["likes"] / v["views"] * 1000, 1)
            if d.get("comments") is not None and v["views"]:
                o["comments_per_1k"] = round(d["comments"] / v["views"] * 1000, 2)
        a = age_days(v.get("channel_url"))
        if a is not None:
            o["channel_age_days"] = a
        outliers.append(o)
    land = {}
    for v in niche_videos(niche, ac, search, chans):
        k = v.get("channel") or "?"
        e = land.setdefault(k, {"channel": k, "url": v.get("channel_url"), "videos_found": 0, "views_found": 0,
                                "median_views": v.get("channel_median"), "subs": v.get("subs"), "best_ratio": 0})
        e["videos_found"] += 1; e["views_found"] += v["views"]; e["best_ratio"] = max(e["best_ratio"], v.get("ratio") or 0)
    total = sum(e["views_found"] for e in land.values()) or 1
    landscape = []
    for e in sorted(land.values(), key=lambda e: -e["views_found"])[:25]:
        e["share_of_views"] = round(e["views_found"] / total, 3)
        a = age_days(e["url"])
        if a is not None:
            e["age_days"] = a
        e["subs"] = e["subs"] or subs_of(e["url"], chans, ages)
        landscape.append(e)
    new_wins = [o for o in outliers if o.get("channel_age_days") is not None and o["channel_age_days"] <= 365 and o["ratio"] >= OUTLIER]
    eng = [o for o in outliers if "likes_per_1k" in o]
    pk = {
        "niche": niche,
        "scan": next((r for r in load("02-scores.json", []) if r["id"] == nid), None),
        "whole_niche": metrics_for_queries(qs, ac, search, chans, ages),
        "engagement": {"videos_measured": len(eng),
                       "median_likes_per_1k": statistics.median([o["likes_per_1k"] for o in eng]) if eng else None,
                       "median_comments_per_1k": statistics.median([o["comments_per_1k"] for o in eng if "comments_per_1k" in o]) if eng else None},
        "new_channel_winners": [{k: o.get(k) for k in ("channel", "title", "ratio", "views", "channel_age_days", "url")} for o in new_wins],
        "sub_niche_searches": query_table,
        "what_people_type": [f"{ph} ({s})" for ph, s in sorted(sc.items(), key=lambda kv: -kv[1])[:150]],
        "top_outliers": outliers,
        "channel_landscape": landscape,
        "measured": f"Factory, {today}",
    }
    os.makedirs(p("packs"), exist_ok=True)
    json.dump(pk, open(p("packs", f"{nid}.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"wrote research/niche/packs/{nid}.json ({len(qs)} searches, {len(outliers)} outliers, {len(new_wins)} new-channel wins)")


def store():
    nid = sys.argv[2]
    path = p("dossiers", f"{nid}.json")
    try:
        d = json.load(open(path, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"cannot read {path}: {e}")
    probs = nichedb.check(d)
    if probs:
        sys.exit("dossier not stored, fix these:\n- " + "\n- ".join(probs))
    scan = next((r for r in load("02-scores.json", []) if r["id"] == nid), {})
    cat = next((n.get("category") for n in load("01-universe.json", []) if n["id"] == nid), None)
    nichedb.store(d, scan.get("score"), cat, f"research/niche/dossiers/{nid}.md")
    log("niche-deep-dive", f"Stored dossier: {d['name']} → {d['verdict']}, potential {d['potential']}/100", kind="step", status="done")
    print(f"stored {nid}: {d['verdict']} {d['potential']}")


def board():
    rows = nichedb.all_niches()
    todo = [x for x in load("03-deepdive-list.json", []) if x["id"] not in {r["id"] for r in rows}]
    json.dump(rows, open(p("05-board.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(p("05-board.md"), "w", encoding="utf-8") as f:
        f.write(f"# Niche board ({len(rows)} niches deep-dived, {len(todo)} still to do, {dt.date.today()})\n\n"
                "Potential = the deep-dive agent's 0-100 score from the dossier. Search / Engage / Compete are the three "
                "must-haves (0-100). Click a niche's dossier for the evidence.\n\n"
                "| # | Niche | Verdict | Potential | Search | Engage | Compete | Scan | Best sub-niche | Best angle | Topics | Top risk |\n"
                "|---|---|---|---|---|---|---|---|---|---|---|---|\n")
        for i, r in enumerate(rows, 1):
            f.write(f"| {i} | [{r['name']}](dossiers/{r['id']}.md) | {r['verdict']} | {r['potential']} | {r['search_score']} | "
                    f"{r['engagement_score']} | {r['competition_score']} | {r['scan_score']} | {r['best_subniche']} | "
                    f"{r['best_angle']} | {r['n_topics']} | {r['top_risk'] or ''} |\n")
        if todo:
            f.write("\n## Still to deep-dive\n" + "".join(f"- {x['name']} (scan {x['scan_score']})\n" for x in todo))
    print(f"board: {len(rows)} done, {len(todo)} to do -> research/niche/05-board.md")


if __name__ == "__main__":
    os.makedirs(DIR, exist_ok=True)
    cmds = {"discover": discover, "channels": channels, "score": score, "deep": deep, "packs": packs,
            "deepdive-list": deepdive_list, "drill-all": drill_all, "drill-status": drill_status, "pack": pack,
            "store": store, "board": board}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds or (sys.argv[1] in ("pack", "store") and len(sys.argv) < 3):
        sys.exit(__doc__)
    cmds[sys.argv[1]]()
