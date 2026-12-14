# Studio Hub (local, live)

Watch the agents work in real time: every command, every page they open (with screenshots),
every video frame they grab, every document they write.

## Run it on your computer
Needs: Git, Python 3, Node 18+, ffmpeg, yt-dlp, Claude Code.
```
git clone https://github.com/shaheerbeig/yt-agent-company.git
cd yt-agent-company
npm install playwright && npx playwright install chromium
python3 hub/server.py
```
Open http://localhost:8765. In a second terminal, in the same folder, run `claude` and give the
Product Owner a job. Hooks in `.claude/settings.json` stream every tool call to the hub, and the
safety guard is active there.

## Agent tools that feed the hub
- `node tools/browse.js <url> --agent <id>`: opens a real page, screenshot to the hub, prints the page text
- `python3 tools/watch.py <video-url> --agent <id>`: stats, transcript, frames of a YouTube video
  (from cloud servers YouTube blocks full reads; it falls back to YouTube's own key frames)
- `python3 tools/yt_outliers.py search "<query>"`: free outlier finder, many channels in parallel
