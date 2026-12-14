# Company rulebook (read before any work)

## Mission
Build a monetised long-form (8-20 min) documentary YouTube channel for a premium
US/UK audience, run by a team of AI agents with the owner (CEO) approving key outputs.

## Non-negotiable rules
1. **CEO approval gates:** niche, video idea, script, title + thumbnail, publishing.
   Nothing passes a gate without a file in `approvals/approved/`.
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
- **Approvals:** write packets to `approvals/pending/` (template: `approvals/TEMPLATE.md`), push a
  branch, and the CEO approves by merging the PR. A GitHub Action then moves the packet to
  `approvals/approved/`. Agents can never write there; `.claude/hooks/studio_guard.py` blocks it,
  and blocks publishing, paid generation and over-budget calls (caps in `ops/budget.json`).
- **Memory:** update `ops/STATE.md` after every job; write CEO feedback into `lessons/`.
- **Tests:** `python3 evals/hooks/test_studio_guard.py` must pass before pushing hook changes.

## Constraints from the CEO's mentor knowledge base
`knowledge-base/playbooks/niche-rules.md` is binding for niche work. In short: 90-day niche lock
(5 Dec 2026 – 5 Mar 2027), budget PKR 5-10k/month, CEO time 2-3 h weekdays / 4-5 h weekends,
YPP bar 8,000 watch hours from 1 Feb 2027, long-form ≥ 8 min, outlier bar 3× channel median.

## Where things are
See `README.md` for the folder map and `docs/decisions/DECISIONS.md` for decisions made so far.

## Status
Foundation phase, milestone M1 (harness). See `ops/STATE.md`. Production style (archival / illustrated / AI) is decided AFTER the niche
and sub-niche are chosen.
