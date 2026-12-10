# Round 2: Owner's answers + decisions in progress (2026-12-06)

## Owner's answers
1. Everything goes to GitHub. Agents must keep working, researching and learning when the owner is offline.
2. Long-form documentary, 8-20 min. Shorts maybe, as a booster. Documentary production + video generation must be DISCUSSED before building.
3. Premium US/UK audience; avoid PK/NP/IN/BD audiences. Budget: Claude Pro only, no paid tools. Build in-house tools where possible, spend only where needed.
4. Owner approves EVERY agent output: niches, video ideas, scripts, thumbnails, posting. Collaborative.
5. Minimum RPM $2-3 as a floor; aim higher.
6. Every agent must perform like a real professional domain expert.

## Facts checked
- Claude Code routines (cloud scheduled tasks): available on Pro. Cap of 5 runs/day on Pro (15 on Max); they also draw from normal usage limits. Research preview.
- vidIQ in this session: FREE plan, 150 credits/month, currently 0 (resets 2026-12-19).
- vidIQ video prices per 8 s clip: MiniMax H3 60, Veo 3.1 Lite 80, Wan 3 100, Seedance 2 280, Veo 3.1 640 credits.
  => a fully AI-generated 12-min video = ~90 clips x 60 = ~5,400 credits BEFORE retakes. Not realistic on this budget.
- Documentary RPM (vendor blogs, rough): $5-12, higher with a US/UK-heavy audience. YPP: 1k subs + 4k watch hours.
- YouTube can't block countries; audience geography is shaped by topic, voice/accent, references, upload time, and avoiding Shorts early.

## Proposed architecture (pending approval)
- GitHub repo = company HQ: agent definitions (.claude/agents), playbooks (skills), knowledge base, lessons learned.
- Routines run the agents on a schedule; each run writes to a branch and opens a PR = an approval request; the owner approves or comments from the GitHub mobile app.
- "Learning" = a lessons file per agent that the PO updates from every approval/rejection, plus a weekly research run. This is memory, not model retraining.

## Production options (to discuss)
A. Fully AI-generated cinematic: too expensive, hardest consistency, highest policy risk.
B. Hybrid archival documentary: public-domain/stock footage + photos + maps + motion graphics (in-house: FFmpeg/Remotion) + 5-10 AI "hero" shots. RECOMMENDED.
C. Illustrated documentary: AI still images in one locked style + parallax/camera motion. Cheap and consistent. Good where no footage exists.
