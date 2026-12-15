# Decision log

| # | Date | Decision | Why | Status |
|---|------|----------|-----|--------|
| D1 | 2026-12-06 | Long-form documentary, 8-20 min | Owner's choice; documentary RPM is commonly reported at $5-12 | Decided |
| D2 | 2026-12-06 | Target US/UK; avoid South Asian audience skew | Higher RPM | Decided |
| D3 | 2026-12-06 | No Shorts for the first ~3 months; later only as cut-downs | Shorts pull a broad, low-RPM audience and confuse a new channel's signals | Decided (2026-12-14) |
| D4 | 2026-12-06 | Budget: Claude Pro + free/in-house tools; spend only where needed | Owner's constraint | Decided |
| D5 | 2026-12-06 | RPM floor $2-3; aim higher | Owner's choice | Decided |
| D6 | 2026-12-06 | CEO approves niche, idea, script, title/thumbnail, publishing | Owner wants to validate every output | Decided |
| D7 | 2026-12-10 | Production style decided AFTER niche + sub-niche | Footage availability depends on the niche | Decided |
| D8 | 2026-12-10 | Private GitHub repo `yt-agent-company` is the company HQ | Owner's choice | Decided |
| D9 | 2026-12-10 | CEO review time: 1-2 h/week | Sets agent output pace | Decided |
| D10 | 2026-12-10 | Harness: worker + separate critic, hooks as hard guardrails, evals, lessons files, routines → PRs | Agents overrate their own work (Anthropic harness research) | Proposed, pending build |
| D11 | 2026-12-06 | Fully AI-generated video is off the table for now | ~5,400+ vidIQ credits per 12-min video; vidIQ is on the free plan (150/month) | Proposed |
| D12 | 2026-12-14 | Batch production (~10 videos per batch), publish only 3-4 per month | CEO likes batch/queue pipelines; slow publishing stays within YouTube policy | Decided |
| D13 | 2026-12-14 | No multi-account rotation or proxies to multiply free tiers, not even for experiments. Scale with rate limiting, caching, fail-over to *other* services, local models, and paying for the one real bottleneck | Breaks service terms; ban risk reaches the channel's Google account | Decided (Claude's line) |
| D14 | 2026-12-14 | Build our own Batch Factory + Studio Hub (queue, workers, broker, photo filter, thumbnail lab, dashboard) | Inspired by the reference reel, legal version | Proposed |

## D15 · Niche first, rebuilt pipeline (2026-12-15) · DECIDED by CEO
All earlier niche research was discarded. New pipeline: Discovery (whole market, 150-300 sub-niches) → Validator
(data + mentor patterns → top 20) → Angle & Format analysts (parallel → top 8) → Tournament (advocate vs prosecutor,
judge, 8→3→1) → CEO approval. Everything else waits for the niche.

## D16 · Factory = our version of Asif's hub (2026-12-15) · DECIDED
SQLite job queue, worker pool with autoscaler, resource broker (rate limits, quotas, credits), health monitor and
cache. Scripts collect data (free, parallel); agents only analyse. Still no proxies or account rotation (D13).

## D17 · Tournament instead of open-ended debate (2026-12-15) · PROPOSED by PO, CEO invited disagreement
Fixed scorecard, eliminating rounds, max 3 rounds, so agents can't drift into polite agreement or argue forever.

## D18 · 360° deep dive per niche, stored in a niche database (2026-12-15) · DECIDED by CEO
Every niche with enough data gets its own investigation: the Factory drills it (A-Z search suggestions, sub-niche
searches, channels, outlier videos, channel ages) for free, then one deep-dive agent writes a dossier (sub-niches,
angles, formats, 30+ topics, the three must-haves, risks, verdict) that is stored in research/niche/niches.db. The
validator and tournament then work from all dossiers. Replaces the v2 "top 20 → angle analysts" step.
Fixes found while testing: "new channel" now means joined in the last 12 months (v2 wrongly read the newest upload);
"small channel" also needs under 100K subscribers; non-English and junk searches are filtered out.
