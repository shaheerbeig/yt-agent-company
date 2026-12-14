# Batch Factory: produce in batches, publish slowly
_v0.1 · 2026-12-14 · PROPOSED. Extends ARCHITECTURE.md §5 (Studio Hub)._

**Principle:** batch the *production*, never the *publishing*. Make ~10 videos in a batch,
publish 3-4 a month. A batch gives a buffer, consistent quality and cheaper tooling. Slow
publishing keeps us clear of YouTube's mass-production rules.

## How a batch flows

```mermaid
flowchart TB
    IB[("Idea Bank<br/>scored ideas")] --> BP["Batch Planner (PO)<br/>picks 10 ideas · balances formats · pre-mortem"]
    BP --> G2{{"CEO approves batch list"}}
    G2 --> Q[["JOB QUEUE<br/>one card per video × stage<br/>priority · retries · ETA · cancel"]]

    Q --> FAN1["Writers' room × N in parallel<br/>(3 angles each → critic picks best)"]
    FAN1 --> G3{{"CEO: scripts (batch review)"}}
    G3 --> Q2[["queue"]]
    Q2 --> W1["Media workers<br/>search · download · photo filter"]
    Q2 --> W2["Voice workers<br/>TTS per script"]
    Q2 --> W3["Motion workers<br/>maps · timelines"]
    Q2 --> W4["Thumbnail lab<br/>3 concepts per video"]
    W1 & W2 & W3 --> R["Render workers<br/>FFmpeg / Remotion"]
    R --> QA{"QA per video"}
    QA -- "fix" --> Q2
    QA --> SHELF[("Ready shelf<br/>finished, approved videos")]
    W4 --> PK{"Packaging critic"} --> SHELF
    SHELF --> CAL["Publishing calendar<br/>3-4/month · US evening slots"]
    CAL --> G5{{"CEO: publish each"}}

    BRK["Resource Broker<br/>quotas · back-off · fail-over · cache"] -.feeds.- W1 & W2 & W3 & W4 & R & FAN1
    HUB["Studio Hub dashboard<br/>queue · workers · quotas · health · live map"] -.watches.- Q & Q2 & BRK
```

## Components we build
| Component | What it does | Built with |
|---|---|---|
| **Job queue** | Every task is a job: `video_id, stage, status, attempts, eta, cost`. Retry with back-off, cancel, priority | SQLite + a small Python worker (`tools/hub/`) |
| **Worker pool + autoscaler** | N parallel workers per job type; scale up when the queue is long, down when the machine is busy (CPU/RAM health) | Python `asyncio` / process pool |
| **Resource broker** | One place that knows every resource's limits: Claude usage, YouTube API 10k units/day, Gemini free tier, Pexels/Pixabay limits, local CPU. Spreads work over time, backs off on 429, switches to a fallback **resource type** (e.g. Pexels → Pixabay → Wikimedia; cloud model → local Ollama) | Token-bucket limiter + fallback chains |
| **Cache** | Never pay or wait twice: API responses, transcripts, downloaded media, TTS audio cached by hash | Disk cache |
| **Photo filter** | Vision check: real photo? on-topic? licence known? no watermark/logo/AI render? | Gemini vision (free tier) or local CLIP |
| **Thumbnail lab** | 3 concepts per video → mockups at mobile size → critic scores (contrast, faces/emotion, ≤4 words, matches title promise) → CEO picks | Image gen + Pillow/Canva templates + vidIQ score |
| **Studio Hub** | Web dashboard: pipeline board per video, queue, workers, quota bars, health, live map, cost ledger | Static web page reading the queue DB |
| **Ready shelf + calendar** | Finished videos wait here; calendar releases 3-4/month | JSON + routine |

## Scaling legitimately (instead of account farms)
| Their technique | Our legal equivalent |
|---|---|
| Rotate 200 accounts + proxies | **One account per service.** Spread calls over time (rate limiter), cache everything, and fail over to a *different free service*, not a fake second identity |
| More accounts when limits hit | **Local models** have no quotas: Ollama (text), Kokoro/Piper (voice), Whisper (captions), CLIP (photo filter), FFmpeg (render) |
| Run 24/7 on a 32-core PC | Cloud sessions now; optional local machine later as a render worker |
| Unlimited parallel script writers | Parallel *angles* inside the Claude usage budget; the critic picks the best |
| When a free tier really isn't enough | Pay for the **one** tool that's the bottleneck (decided by the cost ledger), not more fake accounts |

## Experiment track (for learning)
A sandbox (`experiments/`) where we can stress-test the factory at full speed (e.g. 10-video
dry runs, render benchmarks, queue/autoscaler tuning) using local models, public-domain media and
our own quotas. Outputs stay private and are never published as-is.
