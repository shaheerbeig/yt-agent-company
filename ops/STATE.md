# STATE — handoff file (every agent reads this first, updates it last)

_Last updated: 2026-12-14 by product-owner_

## Phase
M1 Harness (branch `m1-harness`). Next: M2 research tools, M3 niche team.

## Done
- Hooks (`.claude/hooks/studio_guard.py`): no self-approval, publish/generation need approval files, monthly credit caps. 18/18 tests; live self-approval attempt blocked.
- Agents: product-owner, critic, policy-officer.
- Templates: task card, scorecard, approval packet.
- Niche rulebook from the mentor KB: `knowledge-base/playbooks/niche-rules.md`.

## Open questions for the CEO
1. KB favours psychology/self-improvement stickman; D1 says documentary. Proposal: keep format open, niche team scores both.
2. Cadence: 3-4/month (D12) vs mentors' ≥1/week; at 3-4/month only ~10 videos fit inside the 90-day lock.
3. CEO review time: 1-2 h/week (D9) vs KB's 2-3 h weekdays.
4. RPM: no free data source for other channels' RPM -> make it a scored estimate, not a hard gate?

## In review
- Niche rulebook, round 1: critic FIX 2.5/5 (`ops/tasks/T-20261214-niche-rules-review.scorecard.md`). Round 2 rewrite waits on the CEO's answers to the open questions.

## Blocked / waiting
- YouTube Data API key (needed in M2; will be asked via secure form).

## Next step
M2: yt_search, yt_outliers, quota manager + cache.
