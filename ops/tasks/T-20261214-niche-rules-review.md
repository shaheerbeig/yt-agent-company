---
id: T-20261214-niche-rules-review
owner: product-owner
critic: critic
policy: policy-officer
gate: none
budget: { vidiq: 0, tubealfred: 0, exa_agent: 0 }
due: 2026-12-15
status: in-review
---

## Goal
Make `knowledge-base/playbooks/niche-rules.md` strong enough that the M3 niche team can apply it
mechanically and two agents scoring the same niche reach the same verdict.

## Inputs
- knowledge-base/playbooks/niche-rules.md (under review)
- knowledge-base/playbooks/mentor-kb/YouTube_Mentor_Knowledge_Base.txt (source of truth)
- CLAUDE.md, docs/decisions/DECISIONS.md

## Output
- Critic: ops/tasks/T-20261214-niche-rules-review.scorecard.md
- Revised niche-rules.md (if FIX)

## Rubric
| # | Criterion | What a 5 looks like |
|---|-----------|---------------------|
| 1 | Faithful to the KB | Every rule traces to a KB section or is marked as our addition |
| 2 | Measurable | Every hard gate and factor has a number, a method and a data source |
| 3 | Reproducible | Two agents would score the same niche the same way (anchors for 1/3/5) |
| 4 | Policy-safe | YouTube policy gates are correct and current; claims are marked [OFFICIAL] or not |
| 5 | Fits our constraints | Consistent with CLAUDE.md, DECISIONS (D1, D3, D12, D13) and budget/tool limits |
| 6 | Usable | A worker can run it in one pass; conflicts are flagged, not hidden |

## Hard gates
- No rule contradicts CLAUDE.md non-negotiables.
- No number is stated without a source or a "our assumption" label.

## Pre-mortem
| Failure | Mitigation |
|---------|------------|
| Critic rubber-stamps | Fresh context, must spot-check ≥3 claims against the KB text |
| Rules can't be measured with our free tools | Critic checks each metric against tools we have (TubeAlfred, vidIQ free tier, YouTube API) |
| KB and our decisions conflict silently | Critic must list every conflict |

## Log
- Round 1 (2026-12-14): critic FIX, avg 2.5/5. One hard gate failed (numbers without a source or an "our assumption" label). 10 fixes listed in the scorecard. Waiting on CEO answers for the conflicts before round 2.
