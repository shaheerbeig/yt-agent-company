#!/usr/bin/env python3
"""Agent 'watches' a YouTube video: stats, transcript, and frames from the opening and through the video.

  python3 tools/watch.py <video-url> [--agent outlier-analyst] [--frames 6]

Prints: title, channel, views, likes, duration, upload date, chapters, and the transcript
(auto-captions). Saves frames (the hook at 0-30 s plus evenly spaced shots) to ops/hub/shots/,
where they appear live on the hub's screen wall. Uses a low-res stream; nothing is kept but the frames.
"""
import argparse, glob, json, os, re, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hublog import log, shot_path  # noqa: E402


def run(cmd, timeout=300):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def transcript(url, tmp):
    run(["yt-dlp", "--skip-download", "--write-auto-subs", "--write-subs", "--sub-langs", "en.*,en",
         "--sub-format", "vtt", "-o", os.path.join(tmp, "s.%(ext)s"), url])
    files = glob.glob(os.path.join(tmp, "s*.vtt"))
    if not files:
        return ""
    lines, last = [], ""
    for line in open(files[0], encoding="utf-8", errors="ignore"):
        line = re.sub(r"<[^>]+>", "", line).strip()
        if not line or "-->" in line or line.startswith(("WEBVTT", "Kind:", "Language:")) or line == last:
            continue
        lines.append(line); last = line
    return " ".join(lines)


def fallback(a):
    """YouTube blocks full video reads from cloud servers ('confirm you're not a bot').
    Still get title/channel (oEmbed) and YouTube's own 3 auto-frames (25/50/75%) + thumbnail."""
    import urllib.request
    m = re.search(r"(?:v=|youtu\.be/|shorts/)([A-Za-z0-9_-]{11})", a.url)
    if not m:
        log(a.agent, f"Could not read {a.url}", status="error"); sys.exit(1)
    vid = m.group(1)
    info = {}
    try:
        with urllib.request.urlopen(f"https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v={vid}", timeout=20) as r:
            info = json.load(r)
    except Exception:
        pass
    got = []
    for label, name in [("thumbnail", "maxresdefault"), ("25%", "hq1"), ("50%", "hq2"), ("75%", "hq3")]:
        try:
            with urllib.request.urlopen(f"https://i.ytimg.com/vi/{vid}/{name}.jpg", timeout=20) as r:
                data = r.read()
            path, fname = shot_path(a.agent, "jpg")
            open(path, "wb").write(data)
            got.append(f"{label}=ops/hub/shots/{fname}")
            log(a.agent, f"{label} of '{info.get('title', vid)[:60]}'", kind="frame", url=a.url, shot=fname)
        except Exception:
            pass
    log(a.agent, f"Looked at '{info.get('title', vid)[:70]}' (limited mode: no transcript from this server)", status="done", url=a.url)
    print(f"# {info.get('title')}\nchannel: {info.get('author_name')}\nframes: {', '.join(got)}\n"
          "NOTE: full stats/transcript blocked from this server (YouTube bot check). Use vidIQ video_transcript, "
          "or run on the CEO's computer where it works.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url"); ap.add_argument("--agent", default="outlier-analyst"); ap.add_argument("--frames", type=int, default=6)
    a = ap.parse_args()
    log(a.agent, f"Watching {a.url}", url=a.url)
    meta = json.loads(run(["yt-dlp", "-J", "--no-warnings", a.url]).stdout or "{}")
    if not meta:
        return fallback(a)
    dur = meta.get("duration") or 0
    with tempfile.TemporaryDirectory() as tmp:
        text = transcript(a.url, tmp)
        stream = run(["yt-dlp", "-f", "worst[height>=240][ext=mp4]/worst[ext=mp4]/worst", "-g", a.url]).stdout.strip().splitlines()
        shots = []
        if stream and dur:
            times = [3, 15] + [dur * (i + 1) / (a.frames - 1) for i in range(a.frames - 2)]
            for t in times:
                t = min(t, max(dur - 2, 0))
                path, name = shot_path(a.agent, "jpg")
                r = run(["ffmpeg", "-loglevel", "error", "-ss", str(int(t)), "-i", stream[0], "-frames:v", "1", "-vf", "scale=640:-2", "-y", path], timeout=90)
                if r.returncode == 0 and os.path.exists(path):
                    shots.append((int(t), name))
                    log(a.agent, f"Frame at {int(t)//60}:{int(t)%60:02d} of '{meta.get('title','')[:60]}'", status="running", kind="frame", url=a.url, shot=name)
    views = meta.get("view_count") or 0
    log(a.agent, f"Watched '{meta.get('title','')[:70]}' ({views:,} views, {dur//60} min, transcript {len(text.split())} words)", status="done", url=a.url)
    print(f"# {meta.get('title')}\nchannel: {meta.get('channel')} ({meta.get('channel_follower_count')} subs)\n"
          f"views: {views:,}  likes: {meta.get('like_count')}  comments: {meta.get('comment_count')}\n"
          f"duration: {dur//60}:{dur%60:02d}  uploaded: {meta.get('upload_date')}\n"
          f"frames: {', '.join(f'{t}s=ops/hub/shots/{n}' for t, n in shots)}\n")
    if meta.get("chapters"):
        print("chapters: " + " | ".join(f"{int(c['start_time'])//60}:{int(c['start_time'])%60:02d} {c['title']}" for c in meta["chapters"]))
    print("\n## Description\n" + (meta.get("description") or "")[:1500])
    print("\n## Transcript\n" + (text or "(no captions available)")[:20000])


if __name__ == "__main__":
    main()
