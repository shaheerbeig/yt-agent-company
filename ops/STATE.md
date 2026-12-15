# STATE: handoff file (read first, update last)

_Last updated: 2026-12-15 by product-owner_

## Phase: NICHE FIRST (pipeline v2)
Old research was deleted at the CEO's request. Start over with `/find-niche` (see docs/architecture/ARCHITECTURE.md).

| Stage | Output | Status |
|---|---|---|
| 1 Discovery | research/niche/01-universe.json | not started |
| 2 Validation → top 20 | 02-scores.md, 02-top20.json, 03-packs/ | not started |
| 3 Angles & formats → top 8 | 03-angles/*.md, 03-top8.md | not started |
| 4 Tournament → 1 | 04-tournament.md, 04-final-pick.md | not started |
| 5 CEO approval | approvals/approved/A-niche.md | waiting |

## How to run (on the CEO's computer)
Window 1: `python hub/server.py` (open http://localhost:8765)
Window 2: `python -m factory run --max 6` (the data engine)
Window 3: `claude` → `/find-niche`

## Credits (Dec 2026)
vidIQ 75 left (refills 2027-01-14); use only on the final 8. TubeAlfred 0. YouTube API key: not set (optional, `.env`).
