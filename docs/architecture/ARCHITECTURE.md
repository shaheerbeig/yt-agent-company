# Studio architecture v2: niche first

_Revised 2026-12-15 at the CEO's request. Everything after niche selection is paused until the niche is locked._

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
  subgraph HUB[Studio Hub: localhost:8765, live]
    UI[Agents · Screens · Live activity · Factory · Documents]
  end
  subgraph FACTORY[Factory: Asif-style job engine, no tokens]
    Q[(Job queue<br/>SQLite)] --> W1[worker] & W2[worker] & W3[worker] & W4[worker]
    SUP[Supervisor<br/>autoscaler + health monitor] -.spawns / restarts.-> W1
    BR[Resource broker<br/>rate limits · quotas · credits] -.permits.-> W1
    W1 --> C[(Cache + results)]
  end
  S1[1. Niche Discovery agent<br/>whole YouTube universe: finance, news, health,<br/>military, dynasties, ... 150-300 sub-niches] -->|seed queries| Q
  C --> SC[Scorer script<br/>demand · engagement · outliers · saturation · new-channel wins]
  SC --> S2[2. Niche Validator agent<br/>mentor-KB patterns, edge cases, style<br/>→ top 20]
  S2 -->|deep data jobs| Q
  C --> S3[3. Angle & Format analysts, 4 in parallel<br/>5 niches each: what angle, format, titles,<br/>scripts, why people engage → top 8]
  S3 --> S4[4. Tournament<br/>advocate vs prosecutor per niche, judge scores<br/>8 → 3 → 1, fixed scorecard, max 3 rounds]
  S4 --> CEO
  CEO -->|approve| LOCK[Niche locked for 90 days → company switches on]
  FACTORY -. events .-> HUB
  S1 & S2 & S3 & S4 -. events, screenshots .-> HUB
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
| # | Stage | Who | Output |
|---|---|---|---|
| 1 | Discovery | `niche-discovery` agent + Factory (autocomplete, search) | `research/niche/01-universe.json` (150-300 sub-niches with seed queries) |
| 2 | Validation | `niche-scorer` script + `niche-validator` agent | `02-scores.json`, `02-top20.md` |
| 3 | Angle & format | 4 × `angle-analyst` agents in parallel + Factory deep jobs (video stats, transcripts of top openings) | `03-angles/<niche>.md`, `03-top8.md` |
| 4 | Tournament | `advocate`, `prosecutor`, `judge` agents (+ research-desk llm-council / decision-matrix skills where installed) | `04-tournament.md`, `04-final-pick.md` |
| 5 | CEO gate | you | approval recorded; niche locked |

## The scorecard (same for every niche, every round)
| Factor | Measured by | Weight |
|---|---|---|
| Search demand | autocomplete depth and breadth; vidIQ volume (finalists) | 20 |
| Engagement | median views/subs of small channels; likes + comments per 1K views | 20 |
| Small-channel breakouts | # channels with median < 20K views that have a 3x+ video in the last 12 months | 20 |
| Saturation (inverse) | top-3 channels' share of views; uploads in last 90 days | 15 |
| New-channel wins | channels started in last 12 months now with 3x+ hits | 15 |
| Fit for us | faceless, US/UK, producible on our budget, policy-safe | 10 |
Hard stops: Made-for-Kids risk, AI narrator giving health, finance or legal advice, reused or re-read content as the format.

## Paused until the niche is locked
Script, production, packaging and publishing teams. Rules, the guard, approvals and the hub stay on.
