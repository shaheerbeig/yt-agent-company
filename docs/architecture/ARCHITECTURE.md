# Studio architecture v3: niche first, 360° deep dive per niche

_Revised 2026-12-15 (v3: every niche gets its own deep dive and is stored in a niche database)._ _ Everything after niche selection is paused until the niche is locked._

## The one goal right now
Pick ONE sub-niche, with its angle and format, where we have proof that:
1. **people search for it**: autocomplete depth, vidIQ search volume on finalists
2. **people engage with it**: views relative to channel size, likes and comments per view
3. **competition is real but not saturated**: big channels don't take all the views, and new channels (started in the
   last 12 months) are growing in it.

## How it runs

```mermaid
flowchart TB
  CEO((CEO)):::ceo
  S1[1. Discovery agent<br/>60-80 niches across every category<br/>finance, news, health, military, dynasties...] --> SCAN
  SCAN[2. Scan - Factory, free<br/>search + channel sizes per niche<br/>→ ranked list on the hub] --> DRILL
  DRILL[3a. Drill - Factory, free, per niche<br/>A-Z search suggestions → ~20 sub-niche searches<br/>→ 80 channels → outlier videos → channel ages] --> PACK[data pack per niche]
  PACK --> DD[3b. Deep-dive agent, ONE per niche, 3 in parallel<br/>sub-niches · angles · formats · 30+ topics<br/>search / engagement / competition · risks · verdict]
  DD --> DB[(niches.db + dossiers/*.md<br/>every niche, sub-niche, angle,<br/>format, topic, risk)]
  DB --> BOARD[5. Board + Validator<br/>stress tests → 8 finalists<br/>sub-niche + angle + format]
  BOARD --> T[6. Tournament<br/>advocate vs prosecutor, judge<br/>8 → 3 → 1]
  T --> CEO
  CEO -->|approve| LOCK[Niche locked for 90 days]
  classDef ceo fill:#e8251a,color:#fff,stroke:#e8251a
```

### Why scripts collect and agents think
A deep agent costs ~150-250K tokens. Twenty of them would exhaust Claude Pro for hours. So the **Factory** does all data
collection with scripts: YouTube searches, channel stats, video stats, autocomplete, channel age. These are free and run
many at once. **Agents read compact data packs** and do what only they can: judgement, patterns, argument.

## The Factory (what we kept from Asif's hub, done legally)
| Asif hub piece | Ours | Notes |
|---|---|---|
| Job queue | SQLite queue: stage, kind, key, priority, retries; duplicate jobs are skipped | survives restarts |
| Load balancer | **Resource broker**: per-source token buckets (YouTube pages, autocomplete, YouTube API quota, vidIQ credits) | respects limits; never rotates accounts or proxies (D13) |
| Autoscaler | Supervisor grows workers when the queue is long and shrinks them when a source returns errors | 1-8 workers |
| Health monitor | Heartbeats per worker; each source up / degraded / down; dead workers restarted | shown in the hub |
| Cache | Every result is cached by job kind + key (24 h; channel data 7 days) | no repeated calls |
| Live board | Studio Hub "Factory" panel: queue, workers, sources | real time |

## Stages, inputs and outputs
| # | Stage | Who | Output (research/niche/) |
|---|---|---|---|
| 1 | Discovery | `niche-discovery` agent | `01-universe.json`: 60-80 niches, seed queries, drill stems |
| 2 | Scan | Factory + `niche.py score` (no tokens) | `02-scores.md/json` (ranked list, shown on the hub), `03-deepdive-list.json` |
| 3a | Drill | Factory, `niche.py drill-all` (no tokens) | per niche: ~115 A-Z/why/how suggestions, ~20 sub-niche searches, 80 channels, 15 outlier videos, 25 channel ages |
| 3b | Deep dive | `niche-deep-dive` agent, one per niche, 3 at a time | `packs/<id>.json` → `dossiers/<id>.md/.json` → `niches.db` |
| 5 | Shortlist | `niche.py board` + `niche-validator` agent + critic | `05-board.md`, `06-shortlist.md/json` (8 × sub-niche + angle + format) |
| 6 | Tournament | `advocate`, `prosecutor`, `judge`, policy officer, critic | `04-tournament.md`, `04-final-pick.md` |
| 7 | CEO gate | you | approval recorded; niche locked |

Every stage resumes: run `/find-niche` again after a stop and it carries on.

### Measurement rules (what the numbers mean)
- **Outlier** = a long-form video (8+ min) with 3x+ its channel's median views (median of the last 15 long-form uploads).
- **Small channel** = median under 20K views AND under 100K subscribers (where known). Channels with a median
  under 500 views are ignored for ratios (too tiny to mean anything).
- **New channel** = joined YouTube in the last 12 months (the "Joined" date on its About page).
- Sub-niche searches skip games, songs, movie scenes, kids' content and non-English searches (US/UK audience).

## The scorecard (same for every niche, every round)
| Factor | Measured by | Weight |
|---|---|---|
| Search demand | autocomplete depth and breadth; vidIQ volume (finalists) | 20 |
| Engagement | median views/subs of small channels; likes + comments per 1K views | 20 |
| Small-channel breakouts | # small channels (see above) with a 3x+ video | 20 |
| Saturation (inverse) | top-3 channels' share of views; uploads in last 90 days | 15 |
| New-channel wins | channels that joined in the last 12 months with 3x+ videos | 15 |
| Fit for us | faceless, US/UK, producible on our budget, policy-safe | 10 |
Hard stops: Made-for-Kids risk, AI narrator giving health, finance or legal advice, reused or re-read content as the format.

## Paused until the niche is locked
Script, production, packaging and publishing teams. Rules, the guard, approvals and the hub stay on.
