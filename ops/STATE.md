# STATE: handoff file (every agent reads this first, updates it last)

_Last updated: 2026-12-14 by product-owner (cloud session)_

## Where we are
- Harness done: rules (CLAUDE.md), guard hooks, critic loop, chat approvals, live Studio Hub (`python hub/server.py`).
- Niche longlist done: research/niches/2026-12-14-niche-longlist.md (55 niches, top 10).
- Validation done: research/niches/2026-12-14-validation.md
  - GO: Forgotten everyday America 1950s-80s · Dead car brands · Rise-and-fall of US/UK brands
  - MAYBE: survival stories, industrial disasters, Cold War · NO: stickman psychology
  - PO recommendation: ONE channel combining the 3 GO niches ("What happened to the America and Britain we grew up
    with"), one deep story per video, no "100 things" slideshows.

## WAITING ON THE CEO (gate 1: niche)
Ask the CEO to choose: (1) the combined channel [recommended], (2) everyday America alone, (3) dead car brands alone,
(4) other. Record the answer with `python ops/record_approval.py --id A-20261214-niche --gate niche --decision approved --quote "<CEO's words>"`.

## Next after the niche is chosen (automatic, no CEO needed)
1. outlier-analyst: watch the top 5 outlier videos for the chosen niche; write why they work.
2. angle-miner (PO does it until built): 30-50 video ideas from proven outliers, ranked.
3. critic scores the idea list; then ask the CEO to pick topics (gate 2).

## Credits (Dec 2026)
vidIQ: 75 of 150 left (cap 120 logged use). TubeAlfred: 0 left (spent by the validator without approval).

## Known limits
- From cloud servers YouTube blocks full video reads; run watch.py on the CEO's computer for transcripts.
- YouTube Data API key not set yet (put YOUTUBE_API_KEY in .env locally).
