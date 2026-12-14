# Reference reel analysis: "Asif Hub" YouTube automation setup
_Source: Facebook reel by Asif Ghafar (6:54, Urdu). Analysed 2026-12-14: downloaded, 35 frames reviewed, audio transcribed and translated with Whisper._

## What the setup is
A **local web dashboard ("Asif Hub v2.0", localhost:5210)** running on a powerful workstation
(dual Xeon 32 cores / 64 threads, 96 GB RAM, RTX 4060), accessed through Chrome Remote Desktop.
It orchestrates AI agents and many tool accounts to produce videos in batches
(the board shows a batch "B27 setup: 9 longs, no Shorts" for a Russia-topic channel).

## Components seen on screen
| Component | What it does |
|---|---|
| **Load balancer** | Spreads calls across accounts. Modes: round robin, least used today, best score. "Shift on automatic next" when an account fails or hits its limit |
| **Autoscaler** | Adds browser workers when the queue grows (goal 80% busy; "out after 60 s, in after 5 min"). Shows e.g. "downloads 35/35, 42 waiting" |
| **Ego/Egolight browser pool** | 7 boxes × 5 parallel browser downloads (footage/images) |
| **Live map** | Every connected service as a node: Gemini images, Flow (Veo), Flow images, Gemini API, YT Research, Claude Agents, ChatGPT/Codex, Google Drive, free search (ddgs), Openverse, Pexels, Pixabay, ElevenLabs, FameSpeak, Serper, Ollama (local) |
| **Job queue** | Every job with progress, ETA, state, cancel |
| **Hub health** | CPU, free RAM and browser count combined into one health %. Blocks new browsers when busy |
| **Limits & analytics** | Accounts by service (44/200 working), requests today, failures, per-key rate-limit status for Gemini keys |
| **Agent team board** | Per batch: ~11 Script Writers (Codex/Gemini) in parallel, Footage agents (Gemini + YouTube), Voice ×9 (FameSpeak), Images, Thumbnails → **Editor** (checks quality and research) → **QA Checker** |
| **Photo filter, "real photos only"** | Vision check on downloaded images: keeps real, on-topic photos and rejects 3D renders, screenshots and logos (e.g. 13 kept / 23 rejected) |

## What we ADOPT (legitimately)
1. **Job queue + dashboard**: visibility of every running job, its ETA, failures and retries.
2. **Resource broker**: route work across *our own* resources (Claude usage windows, free API quotas,
   local CPU), with back-off and automatic fail-over when a quota is hit.
3. **Autoscaling workers** for heavy, parallel-safe work (downloads, renders, transcription), capped by machine health.
4. **Fan-out → editor → QA**: parallel drafts, then one editor and one QA gate. Same shape as our worker ⇄ critic harness.
5. **Photo filter**: a vision gate for real, on-topic, licensed images. Essential for a documentary channel.
6. **Live map of tools**: shows which integrations are up, limited or down.

## What we REJECT, and why
| Practice in the reel | Why not for us |
|---|---|
| ~200 accounts (42 Google accounts, 25 Gemini keys, 43 Flow accounts…) rotated with **proxies** to multiply free tiers | Breaks those services' terms; proxies to dodge detection make it worse. Bans can cascade to the Google account that owns the YouTube channel |
| Batches of 9 long videos at once, 11 script writers in parallel | YouTube's inauthentic content policy (July 2026) demonetises mass-produced, repetitive content. Our edge is quality: 1 strong video/week |
| A 32-core workstation running 24/7 | We don't have that. Our heavy lifting runs in Claude Code cloud sessions + free APIs; a local machine can be added later for rendering |

## Bottom line
The reel shows a strong **operations layer** (queue, broker, autoscaler, health, dashboard, filters).
We copy that layer, power it with legitimate resources, and put our effort where it matters:
research depth, critic loops and CEO taste. That becomes the "Studio Hub" in `docs/architecture/ARCHITECTURE.md` §5.
