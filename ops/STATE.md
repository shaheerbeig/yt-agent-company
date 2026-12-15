# STATE: handoff file (read first, update last)

_Last updated: 2026-12-15 by product-owner_

## Phase: NICHE FIRST (pipeline v3: 360° deep dive per niche)
Run `/find-niche`. It resumes from whatever exists in research/niche/.

| Step | Output | Status |
|---|---|---|
| 1 Discovery | 01-universe.json | not started |
| 2 Scan | 02-scores.md, 03-deepdive-list.json | not started |
| 3 Drill + deep dives | packs/, dossiers/, niches.db | not started |
| 5 Shortlist → 8 | 05-board.md, 06-shortlist.md | not started |
| 6 Tournament → 1 | 04-tournament.md, 04-final-pick.md | not started |
| 7 CEO approval | approvals/approved/A-niche.md | waiting |

## How to run (on the CEO's computer)
Window 1: `python hub/server.py` (open http://localhost:8765)
Window 2: `python -m factory run --max 6` (the data engine)
Window 3: `claude` → `/find-niche`

## Credits (Dec 2026)
vidIQ 75 left (refills 2027-01-14); use only on the final 8. TubeAlfred 0. YouTube API key: not set (optional, `.env`).
