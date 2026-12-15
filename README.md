# YT Agent Company

A private "company" of AI agents that researches, plans and produces long-form
documentary YouTube videos for a premium US/UK audience. The owner (CEO) approves
every important output.

> Status: **Foundation / discovery.** No agent is live yet.

## How the company is organised

```
CEO (owner)  ── approves niches, video ideas, scripts, thumbnails/titles, publishing
   │
Product Owner (orchestrator + knowledge keeper + first decision maker)
   │
   ├── Niche Finder  ⇄  Niche Validator (red team)
   ├── Sub-niche & Angle Miner (A)  +  Outlier Video Analyst (B)
   ├── Script Writer ⇄ Script Editor ⇄ "Skeptical US viewer"
   ├── Production crew: Director, Visual/Archive researcher, Motion, Sound → Master Prompt
   ├── Video assembly crew  ⇄  QA critic (loops until pass)
   └── Title crew → Thumbnail designer
```

Every worker has a separate critic. Agents never grade their own work.

## Folder map

| Folder | What lives there |
|---|---|
| `CLAUDE.md` | Company rulebook every agent reads first |
| `docs/STATUS.md` | **What is done, what is needed, what is next** |
| `docs/discovery/` | Notes from the CEO ↔ Claude planning rounds |
| `docs/decisions/` | Decision log (what we decided, when and why) |
| `docs/architecture/` | System architecture + diagrams (start here) |
| `docs/research/` | Research reports (tools, skills, policy, market) |
| `knowledge-base/policy/` | YouTube policy, copyright and legal guardrails |
| `knowledge-base/niches/` | Niche research, validation reports, scorecards |
| `knowledge-base/channels/` | Competitor and outlier channel files |
| `knowledge-base/playbooks/` | Expert playbooks (how a pro does each job) |
| `.claude/agents/` | Agent definitions (one file per agent) |
| `.claude/skills/` | Skills the agents use (vetted copies) |
| `.claude/hooks/` | Hard guardrails enforced in code |
| `approvals/` | Items waiting for or given CEO approval |
| `lessons/` | One lessons file per agent, built from CEO feedback |
| `tools/` | In-house tools (scripts for FFmpeg, transcripts, etc.) |


## Niche pipeline v2 (2026-12-15)
- `factory/`: data engine (job queue, workers, autoscaler, rate limits, health, cache). `python -m factory run`
- `pipeline/niche.py`: turns agent output into Factory jobs, and Factory results into scores, drills and data packs
- `pipeline/nichedb.py`: the niche database (research/niche/niches.db): niches, sub-niches, angles, formats, topics, risks
- `research/niche/`: stage outputs (01 universe → 02 scan → packs/ + dossiers/ per niche → 05 board → 06 shortlist → 04 tournament and final pick)
- `.claude/agents/`: niche-discovery, niche-deep-dive, niche-validator, advocate, prosecutor, judge, critic, policy-officer
- `.claude/commands/find-niche.md`: run the whole thing with `/find-niche`
- `hub/`: live control room (`python hub/server.py`), including the Factory panel
