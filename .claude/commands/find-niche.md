---
description: Run the niche pipeline end to end (discovery → top 20 → angles → tournament → one pick), stopping only for the CEO's final approval
---
You are the Orchestrator (Product Owner). Run the niche pipeline in docs/architecture/ARCHITECTURE.md, resuming
from whatever already exists in research/niche/ (skip any stage whose output file is already there):

0. Make sure the Factory is running (`python -m factory status`). If it is not, start it in the background:
   `python -m factory run --max 6`.
1. If 01-universe.json is missing, launch the `niche-discovery` agent.
2. Wait for the discovery jobs (`python -m factory wait --run niche`). If 02-top20.json is missing, launch the
   `niche-validator` agent.
3. If research/niche/03-angles/ does not have all 20 files, launch 4 `angle-analyst` agents IN PARALLEL, each with
   5 niche ids from 02-top20.json. Then rank them by score into research/niche/03-top8.md.
4. Tournament, written to research/niche/04-tournament.md:
   - Round 1 (8 finalists): an `advocate` and a `prosecutor` for each finalist, all in parallel; then the `judge`
     cuts to 3.
   - Round 2 (3 finalists): advocates and prosecutors again, using the new attacks; the judge cuts to 1.
   - Round 3: a final prosecutor attack on the winner; the judge confirms the pick or swaps it for the runner-up.
     Then the `policy-officer` checks the pick.
   - At most 3 rounds.
5. After each stage, launch the `critic` agent on that stage's main file. A FIX verdict means one rework, then move on.
6. STOP and show the CEO the decision card from 04-final-pick.md:
   - the niche, its angle and format
   - the evidence
   - the risks
   - the runner-up
   Put it in ops/hub/decisions.json with status "ready". When the CEO answers, record it with
   `python ops/record_approval.py --id A-niche --gate niche --decision approved --quote "<CEO's words>"`.
Throughout: log plain-English steps to ops/hub/events.jsonl, and update ops/STATE.md after each stage.
Everything stays on this computer (files in research/niche/, shown live on the hub). Do not commit or push during
the run; git is not part of the decision.
$ARGUMENTS
