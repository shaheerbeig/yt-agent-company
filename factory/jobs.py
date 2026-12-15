"""Job handlers: each takes a payload dict and returns a JSON-able result. Free sources first.

kind            source         what it returns
autocomplete    autocomplete   YouTube search suggestions for a phrase (demand signal, free)
yt_search       youtube        top N search results: video, channel, views, duration
yt_channel      youtube        a channel's last N uploads with views + median of long-form
yt_channel_age  youtube        date the channel was created, from its About page (new-channel test)
yt_video        youtube_full   full video stats: likes, comments, upload date, subs, tags
yt_api          yt_api         any YouTube Data API v3 GET (needs YOUTUBE_API_KEY), counts quota units
"""
import json, os, statistics, subprocess, urllib.parse, urllib.request

from . import core

TTL = {"autocomplete": 86400, "yt_search": 86400, "yt_channel": 3 * 86400, "yt_channel_age": 30 * 86400,
       "yt_video": 3 * 86400, "yt_api": 86400}
SOURCE = {"autocomplete": "autocomplete", "yt_search": "youtube", "yt_channel": "youtube",
          "yt_channel_age": "youtube", "yt_video": "youtube_full", "yt_api": "yt_api"}
API_COST = {"search": 100, "videos": 1, "channels": 1, "playlistItems": 1}


def source_of(kind):
    return SOURCE[kind]


def job_key(kind, p):
    if kind in ("autocomplete", "yt_search"):
        return f"{p['q'].strip().lower()}|{p.get('n', '')}"
    if kind in ("yt_channel", "yt_channel_age"):
        return p["url"].rstrip("/").lower()
    if kind == "yt_video":
        return p["id"]
    if kind == "yt_api":
        return p["path"] + "?" + urllib.parse.urlencode(sorted(p.get("params", {}).items()))
    return json.dumps(p, sort_keys=True)


class BotCheck(Exception):
    """YouTube asked to confirm we're not a bot (happens from cloud servers, rarely at home)."""


def ytdlp(args, timeout=120):
    out = subprocess.run(["yt-dlp", "-J", "--no-warnings", *args], capture_output=True, text=True, timeout=timeout)
    if out.returncode != 0:
        err = out.stderr.strip()[-400:]
        if "not a bot" in err or "Sign in to confirm" in err:
            raise BotCheck(err)
        raise RuntimeError(err or f"yt-dlp exit {out.returncode}")
    return json.loads(out.stdout)


def _ua_get(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def autocomplete(p):
    q = p["q"]
    url = "https://suggestqueries.google.com/complete/search?" + urllib.parse.urlencode(
        {"client": "firefox", "ds": "yt", "hl": p.get("hl", "en"), "gl": p.get("gl", "us"), "q": q})
    data = json.loads(_ua_get(url))
    return {"q": q, "suggestions": data[1] if len(data) > 1 else []}


def yt_search(p):
    n = int(p.get("n", 20))
    d = ytdlp(["--flat-playlist", f"ytsearch{n}:{p['q']}"])
    rows = []
    for e in d.get("entries", []) or []:
        rows.append({"id": e.get("id"), "title": e.get("title"), "channel": e.get("channel"),
                     "channel_url": e.get("channel_url") or (f"https://www.youtube.com/channel/{e['channel_id']}" if e.get("channel_id") else None),
                     "views": e.get("view_count"), "minutes": round((e.get("duration") or 0) / 60, 1)})
    return {"q": p["q"], "results": rows}


def yt_channel(p):
    url = p["url"].rstrip("/")
    n = int(p.get("n", 30))
    d = ytdlp(["--flat-playlist", "--playlist-end", str(n), url + "/videos"])
    vids = [{"id": e.get("id"), "title": e.get("title"), "views": e.get("view_count"),
             "minutes": round((e.get("duration") or 0) / 60, 1)} for e in d.get("entries", []) or [] if e.get("view_count") is not None]
    long_form = [v for v in vids if v["minutes"] >= 8]
    base = (long_form or vids)[:15]
    med = statistics.median([v["views"] for v in base]) if base else 0
    for v in vids:
        v["outlier"] = round(v["views"] / med, 1) if med else None
    return {"url": url, "channel": d.get("channel") or d.get("title"), "subs": d.get("channel_follower_count"),
            "median_views": med, "long_form_share": round(len(long_form) / len(vids), 2) if vids else None, "videos": vids}


def yt_channel_age(p):
    """When the channel was created ("Joined ..." on its About page). One light page request, no video reads."""
    import datetime as _dt, re
    url = p["url"].rstrip("/")
    req = urllib.request.Request(url + "/about", headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept-Language": "en-US,en;q=0.9",
        "Cookie": "CONSENT=YES+1; SOCS=CAI"})
    with urllib.request.urlopen(req, timeout=30) as r:
        h = r.read().decode("utf-8", "replace")
    if "Sign in to confirm" in h and "joinedDateText" not in h:
        raise BotCheck("about page asked to sign in")
    m = re.search(r'"joinedDateText":\{"content":"Joined ([^"]+)"', h) or re.search(r'Joined ([A-Z][a-z]{2} \d{1,2}, \d{4})', h)
    if not m:
        raise RuntimeError("no join date on the About page")
    joined = _dt.datetime.strptime(m.group(1).strip(), "%b %d, %Y").strftime("%Y%m%d")
    subs = re.search(r'"([\d.,]+[KMB]?) subscribers"', h)
    # first_upload kept as the field name the scorers read; it holds the channel's join date
    return {"url": url, "joined": joined, "first_upload": joined, "subs_text": subs.group(1) if subs else None}


def yt_video(p):
    d = ytdlp(["--skip-download", f"https://www.youtube.com/watch?v={p['id']}"])
    return {"id": p["id"], "title": d.get("title"), "channel": d.get("channel"), "channel_url": d.get("channel_url"),
            "subs": d.get("channel_follower_count"), "views": d.get("view_count"), "likes": d.get("like_count"),
            "comments": d.get("comment_count"), "upload_date": d.get("upload_date"),
            "minutes": round((d.get("duration") or 0) / 60, 1), "tags": (d.get("tags") or [])[:20],
            "chapters": [c.get("title") for c in (d.get("chapters") or [])][:30],
            "description": (d.get("description") or "")[:800]}


def api_key():
    key = os.environ.get("YOUTUBE_API_KEY")
    env = os.path.join(core.ROOT, ".env")
    if not key and os.path.exists(env):
        for line in open(env, encoding="utf-8"):
            if line.strip().startswith("YOUTUBE_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"')
    return key


def yt_api(p):
    key = api_key()
    if not key:
        raise RuntimeError("no YOUTUBE_API_KEY (put it in .env)")
    url = f"https://www.googleapis.com/youtube/v3/{p['path']}?" + urllib.parse.urlencode({**p.get("params", {}), "key": key})
    return json.loads(_ua_get(url, timeout=30))


HANDLERS = {"autocomplete": autocomplete, "yt_search": yt_search, "yt_channel": yt_channel,
            "yt_channel_age": yt_channel_age, "yt_video": yt_video, "yt_api": yt_api}


def cost_of(kind, payload):
    return API_COST.get(payload.get("path", ""), 1) if kind == "yt_api" else 1
