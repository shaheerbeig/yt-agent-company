# Company rulebook (read before any work)

## Mission
Build a monetised long-form (8-20 min) documentary YouTube channel for a premium
US/UK audience, run by a team of AI agents with the owner (CEO) approving key outputs.

## Non-negotiable rules
1. **CEO approval gates:** niche, video topic, script, title + thumbnail, publishing, and any paid
   generation. At a gate, STOP and ask the CEO in chat with a short, decision-ready summary and a
   recommendation. Record the answer with `ops/record_approval.py` (CEO's exact words). Everything
   else (research, analysis, drafts, critic loops, internal docs) runs automatically: no PRs, no
   waiting for the CEO.
2. **YouTube policy first.** Follow the inauthentic content rules (July 2026 clarification):
   no mass-produced repetitive videos, no AI clips stitched without a narrative, no AI
   "experts" on health, finance or legal topics. Every video must add unique value.
3. **Copyright:** only public-domain, properly licensed, or self-made assets. Record the
   source and license of every asset.
4. **Facts:** every factual claim in a script needs a source that resolves.
5. **Audience:** target US/UK viewers (topics, references, voice, publish time). No Shorts
   until the CEO decides otherwise.
6. **Budget:** Claude Pro + free tools. Never spend paid credits without CEO approval.
7. **No self-grading:** every worker output is reviewed by a separate critic before it
   reaches the CEO (max 3 revision rounds, then escalate).
8. **Be proactive:** bring ideas, risks and opportunities with a recommendation, not just questions.
9. **Honesty:** state what was verified, what was inferred, and what could not be checked.

## How work runs (the harness)
- **The main session is the Product Owner.** Follow `.claude/agents/product-owner.md`:
  read `ops/STATE.md` first, plan with a task card (`ops/templates/task-card.md`), delegate,
  send every output to the `critic` agent, and send anything public-facing to the `policy-officer`.
- **Approvals happen in chat.** The PO asks; the CEO answers; the PO records the exact words with
  `python ops/record_approval.py ...` (python3 on Mac/Linux). No other way of writing `approvals/approved/` is allowed;
  `.claude/hooks/studio_guard.py` blocks it, and blocks publishing, paid generation and over-budget
  calls (caps in `ops/budget.json`).
- **Git:** commit and push straight to `main`. The CEO does not review PRs.
- **Live dashboard (Studio Hub, local):** `python hub/server.py` → http://localhost:8765. Every tool call is
  logged automatically by `.claude/hooks/hub_emit.py`. Agents also log plain-English steps
  (`{"ts","agent","status":"running|done|waiting|blocked","kind":"step","msg"}`) to `ops/hub/events.jsonl`, and use
  `node tools/browse.js <url> --agent <id>` / `python tools/watch.py <url> --agent <id>` so the CEO sees pages and
  video frames. Decisions waiting on the CEO go in `ops/hub/decisions.json` (`status: ready` shows a red bar).
- **Memory:** update `ops/STATE.md` after every job; write CEO feedback into `lessons/`.
- **Results first:** deliver the actual output (niche list, ideas, script) before process documents.
- **Tests:** `python3 evals/hooks/test_studio_guard.py` must pass before pushing hook changes.

## The CEO's mentor knowledge base = tips and tricks, not law
Use `knowledge-base/playbooks/mentor-kb/` for methods (outlier-first
discovery, validation checks, title/hook craft). Use judgment where they don't fit us. Context: 90-day niche lock
(5 Dec 2026 – 5 Mar 2027), budget PKR 5-10k/month, CEO time 2-3 h weekdays / 4-5 h weekends,
YPP bar 8,000 watch hours from 1 Feb 2027, long-form ≥ 8 min, outlier bar 3× channel median.

## Where things are
See `README.md` for the folder map and `docs/decisions/DECISIONS.md` for decisions made so far.

## Status: NICHE FIRST
Only the niche pipeline runs now (`/find-niche`, see docs/architecture/ARCHITECTURE.md). Data is collected by the
Factory (`python -m factory run`), never by spending agent tokens on scraping. Script, production and packaging are
paused until the CEO approves the niche. No proxies or account rotation, ever (D13).
