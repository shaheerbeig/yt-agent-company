# Project status
_Updated 2026-12-14_

## ✅ Done
| Item | Where |
|---|---|
| Brief understood, 5 planning rounds documented | `docs/discovery/` |
| Private GitHub repo = company HQ, folder layout | repo root, `README.md` |
| Company rulebook (rules, policy, budget, gates) | `CLAUDE.md` |
| Decision log (13 decisions) | `docs/decisions/DECISIONS.md` |
| Policy research: YouTube inauthentic content rules (July 2026) | `docs/discovery/round-1…md` |
| Cost research: vidIQ prices, Claude Pro routine limits | `docs/discovery/round-2…md` |
| Harness design (worker ⇄ critic, hooks, evals, lessons) | `docs/discovery/round-3…md` |
| Skills/plugins/repos catalog (2 rounds, licences checked) | `docs/research/skills-catalog.md`, `skills-round-2.md` |
| Reference reel ("Asif Hub") analysed: what to adopt / reject | `docs/research/reel-analysis-asif-hub.md` |
| Architecture "Studio OS" + 3 diagrams | `docs/architecture/ARCHITECTURE.md`, `img/` |
| Batch Factory design (batch production, 3-4 publishes/month) | `docs/architecture/BATCH-FACTORY.md` |
| Setup checklist | `docs/setup-checklist.md` |

## 🔌 Connections (checked 2026-12-14)
| Tool | State |
|---|---|
| vidIQ | ✅ New account connected: **150 / 150 credits** (free plan, refills 2027-01-14). Spend only on niche/outlier research; budget hook to guard it |
| Exa (connector) | ✅ working |
| Exa (plugin copy) | needs sign-in (not required: the connector works) |
| TubeAlfred | ✅ Working (tested). **1 credit per call, 49 left.** Use for targeted lookups; bulk scanning goes through the free YouTube Data API |
| YouTube Transcriber, Image Deep Research, Research Desk, market-researcher | ✅ installed |
| GitHub | ✅ repo attached; push works |
| API keys (YouTube, Gemini, Pexels, Pixabay, Freesound) | CEO has them; entered via secure form when first needed (never in chat) |

## ⏳ Needed before / during execution
1. ~~CEO: sign in to TubeAlfred; confirm vidIQ account~~ ✅ done 2026-12-14
2. CEO: approve `ARCHITECTURE.md` + `BATCH-FACTORY.md` (or request changes).
3. Claude: save API keys as environment secrets (secure form), ideally in a dedicated `yt-agent-company` cloud environment instead of the Default one.
4. Claude: vet and vendor the first skills (skill-creator, humanizer, ravsau packaging/outliers).

## ▶️ Execution plan
| Phase | Build | CEO gate |
|---|---|---|
| 1 | Harness: PO + critic, hooks, task cards, STATE.md, evals, Policy officer | PO's first PR: guardrails doc |
| 2 | **Niche finding**: Niche Scout ⇄ Red Team, `yt_search`/`yt_outliers` tools, Radar routine | Gate 1: niche |
| 3 | Strategy: Angle Miner + Outlier Forensics, Format Bible, Idea Bank | Gate 2: ideas / batch list |
| 4 | Writers' room | Gate 3: scripts |
| 5 | Production style decision + Batch Factory (queue, workers, media, voice, thumbnails, hub) | first master prompts |
| 6 | Post-production + QA | Gate 4: first finished videos |
| 7 | Packaging + Studio Hub dashboard | titles + thumbnails |
| 8 | Publishing calendar + analytics flywheel | Gate 5: first upload |
