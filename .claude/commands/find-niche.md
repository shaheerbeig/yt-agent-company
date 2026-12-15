---
description: Run the niche pipeline (scan the market → 360° deep dive on every niche → stress-test → tournament → one pick), resuming where it stopped; asks the CEO only at the end. Optional argument - niche ids to deep-dive only those.
---
You are the Orchestrator (Product Owner). Run the pipeline in docs/architecture/ARCHITECTURE.md. RESUME: skip any step
whose output already exists. Keep your own context small: agents and scripts do the work, you coordinate.

If arguments were given ($ARGUMENTS), they are niche ids: only run steps 0, 3 and 4 for those niches, then stop and
report their verdicts.

0. **Factory on.** `python -m factory status`. If no live supervisor, start it in the background:
   `python -m factory run --max 6`.
1. **Discovery.** If research/niche/01-universe.json is missing, launch the `niche-discovery` agent.
2. **Scan (Factory, free).** If 02-scores.json is missing: `python -m factory wait --run niche`, then
   `python pipeline/niche.py channels`, wait again, then `python pipeline/niche.py score` and
   `python pipeline/niche.py deepdive-list`. Show the CEO the ranked list in chat (top 15 lines of 02-scores.md and
   how many niches will be deep-dived). Do not wait for an answer: carry on.
3. **Deep data (Factory, free).** Start `python pipeline/niche.py drill-all` in the background (it runs until every
   listed niche has its data; it can take a few hours). It writes research/niche/03-drill-status.json.
4. **Deep dives (one agent per niche).** Loop until every niche in 03-deepdive-list.json has a stored dossier
   (`python pipeline/niche.py board` lists what is still to do):
   - take the next niches whose status in 03-drill-status.json is "complete" (refresh it with
     `python pipeline/niche.py drill-status`), best scan score first
   - for each: `python pipeline/niche.py pack <id>`, then launch a `niche-deep-dive` agent with the id
   - run 3 agents IN PARALLEL at a time; when a batch ends, start the next
   - if a dossier fails `store`, send it back to its agent once with the problems
   - every 10 dossiers, run `python pipeline/niche.py board` and tell the CEO in 3 lines how it looks so far
5. **Shortlist.** When all dossiers are stored: `python pipeline/niche.py board`, then launch the `niche-validator`
   agent → 06-shortlist.json / .md (8 finalists, each a sub-niche + angle + format). Then the `critic` checks
   06-shortlist.md and the 8 finalists' dossiers. A FIX verdict means one rework, then move on.
6. **Tournament**, written to research/niche/04-tournament.md:
   - Round 1 (8 finalists): an `advocate` and a `prosecutor` for each finalist, all in parallel; then the `judge`
     cuts to 3.
   - Round 2 (3 finalists): advocates and prosecutors again, answering the earlier attacks; the judge cuts to 1.
   - Round 3: a final prosecutor attack on the winner; the judge confirms or swaps for the runner-up and writes
     04-final-pick.md. Then the `policy-officer` checks the pick, and the `critic` checks 04-final-pick.md.
7. **CEO gate.** STOP and show the CEO a short decision card from 04-final-pick.md:
   - the niche, sub-niche, angle and format
   - proof of the three must-haves (search, engagement, competition) with numbers
   - the 3 strongest attacks and the answers
   - the runner-up
   Put it in ops/hub/decisions.json with status "ready". When the CEO answers, record it with
   `python ops/record_approval.py --id A-niche --gate niche --decision approved --quote "<CEO's words>"`.

Throughout: log plain-English steps to ops/hub/events.jsonl and update ops/STATE.md after each step.
Everything stays on this computer (research/niche/, niches.db, shown live on the hub). Do not commit or push.
If Claude's usage limit stops you, nothing is lost: the CEO runs /find-niche again and you resume.
