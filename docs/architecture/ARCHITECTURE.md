# Studio OS: architecture of the YT Agent Company
_v0.1 · 2026-12-14 · status: PROPOSED (waiting for CEO approval)_

The idea in one line: **a small film studio where agents do the work, critics check it,
a hub runs and watches the machinery, and the CEO spends their 1-2 hours/week only on research
direction, approvals and taste.**

---

## 1. The five layers

```mermaid
flowchart TB
    subgraph L0["L0 · CEO COCKPIT (you)"]
        PR["GitHub pull requests<br/>= approval inbox"]
        DASH["Studio Hub dashboard<br/>pipeline · queue · quotas · health"]
        DIG["Daily digest from the PO"]
    end

    subgraph L1["L1 · CONTROL PLANE"]
        PO["Product Owner<br/>(orchestrator)"]
        POL["Policy & Rights Officer<br/>(compliance gate)"]
        BRK["Resource Broker<br/>quotas · budget · queue · retries"]
        SCH["Scheduler<br/>cloud routines (5/day on Pro)"]
    end

    subgraph L2["L2 · DEPARTMENTS (every worker has a separate critic)"]
        D1["1 Intelligence<br/>niche scout ⇄ red team"]
        D2["2 Strategy<br/>angle miner + outlier forensics"]
        D3["3 Writers' room<br/>research · script · edit · viewer panel"]
        D4["4 Pre-production<br/>director · archive · motion · sound · voice"]
        D5["5 Post-production<br/>assembly ⇄ QA"]
        D6["6 Packaging<br/>titles · thumbnails"]
        D7["7 Publish & Learn<br/>publisher · analytics · lessons"]
    end

    subgraph L3["L3 · IN-HOUSE TOOLS (tools/)"]
        T1["yt_outliers · yt_search · transcripts"]
        T2["media_search (Openverse, Wikimedia,<br/>NASA, LoC, Archive.org, Pexels)"]
        T3["photo_filter (real-only vision check)"]
        T4["tts · captions · render · qc_checks"]
        T5["budget ledger · asset license ledger"]
    end

    subgraph L4["L4 · MEMORY"]
        KB["Knowledge base<br/>policy · niches · channels · playbooks"]
        BIB["Channel Bible + Format Bible"]
        LES["Lessons per agent<br/>+ CEO taste profile"]
        EV["Evals (golden tests)"]
    end

    L0 <--> L1
    L1 --> L2
    L2 --> L3
    L2 <--> L4
    L1 <--> L4
```

| Layer | What it is | Made with |
|---|---|---|
| L0 Cockpit | Where you look and decide | GitHub PRs (mobile app), a hub dashboard page, a daily digest |
| L1 Control plane | Plans, routes, guards, schedules | PO agent, Policy officer agent, broker + scheduler (Claude routines + small scripts) |
| L2 Departments | Do the work in worker ⇄ critic pairs | Claude Code subagents (`.claude/agents/`) + skills |
| L3 Tools | Deterministic, free, in-house | Python/Node scripts in `tools/`, wrapped as skills |
| L4 Memory | What the company knows and has learned | Markdown + JSON in this repo |

---

## 2. End-to-end pipeline (one video)

```mermaid
flowchart TB
    CEO(["CEO brief"]) --> PO["Product Owner<br/>plan + pre-mortem"]

    subgraph INT["1 · Intelligence"]
        NS["Niche Scout"] --> NR{"Red Team<br/>validator"}
        NR -- "weak: back with reasons" --> NS
    end
    PO --> NS
    NR -- "pass" --> G1{{"GATE 1<br/>CEO: niche"}}

    subgraph STR["2 · Strategy"]
        AM["Angle Miner (A)<br/>niche → sub-niche → angles → formats"]
        OF["Outlier Forensics (B)<br/>watches winners: why they work"]
        AM <--> OF
        OF --> FB[("Format Bible")]
    end
    G1 --> AM
    FB --> IB["Idea Bank<br/>scored ideas"]
    IB --> G2{{"GATE 2<br/>CEO: video idea"}}

    subgraph WR["3 · Writers' room"]
        RS["Researcher<br/>sources + fact sheet"] --> SW["Script Writer"]
        SW --> SE{"Script Editor<br/>humanizer + retention"}
        SE --> VP{"Viewer Panel<br/>3 US/UK personas"}
        SE -- "revise" --> SW
        VP -- "revise" --> SW
        FC{"Fact Checker"} -.checks.- SE
    end
    G2 --> RS
    VP -- "pass" --> G3{{"GATE 3<br/>CEO: script"}}

    subgraph PRE["4 · Pre-production"]
        DIR["Director<br/>shot list = MASTER PROMPT"]
        AR["Archive Researcher<br/>licensed media"] --> PF{"Photo Filter<br/>real · on-topic · licensed"}
        MO["Motion Designer<br/>maps · timelines · text"]
        SD["Sound<br/>music · SFX"]
        VO["Voice<br/>narration"]
        DIR --> AR & MO & SD & VO
    end
    G3 --> DIR

    subgraph POST["5 · Post-production"]
        AS["Assembler<br/>FFmpeg / Remotion"] --> QA{"QA<br/>tech gates + watch-through<br/>+ compare with winners"}
        QA -- "issues list" --> AS
    end
    PF & MO & SD & VO --> AS

    subgraph PKG["6 · Packaging"]
        TT["Title crew"] <--> TH["Thumbnail designer"]
        TT --> PK{"Packaging critic<br/>CTR · promise matches video"}
    end
    QA -- "pass" --> TT
    PK --> POLG{"Policy & Rights check"}
    POLG --> G4{{"GATE 4<br/>CEO: video + title + thumb"}}

    subgraph PUB["7 · Publish & Learn"]
        PB["Publisher<br/>upload · schedule (US evening)"] --> AN["Analytics<br/>48h · 7d · 28d"]
        AN --> LS["Lessons → playbooks<br/>+ Format Bible"]
    end
    G4 --> G5{{"GATE 5<br/>CEO: publish"}} --> PB
    LS -. "feeds back" .-> PO
    LS -. "feeds back" .-> FB
```

**Five CEO gates:** niche, idea, script, finished package (video + title + thumbnail), publish.
**Diamond shapes** are critics. Nothing reaches you that a critic hasn't passed (max 3 rounds; then it escalates with the disagreement shown).

---

## 3. The harness: how one agent does one job

```mermaid
sequenceDiagram
    autonumber
    participant PO as Product Owner
    participant W as Worker agent
    participant T as Tools / skills
    participant C as Critic agent
    participant H as Hooks (code guardrails)
    participant M as Memory
    participant CEO as CEO (PR)

    PO->>W: task card (goal, inputs, rubric, budget, deadline)
    W->>M: read playbook + lessons + Bibles
    loop think → act → observe
        W->>T: tool call
        H-->>W: block if rule broken (budget, license, policy)
        T-->>W: result
    end
    W->>C: draft + evidence
    C->>C: score vs rubric (fresh context, few-shot calibrated)
    alt score below bar (max 3 rounds)
        C-->>W: specific fixes
    else pass
        C-->>PO: approved draft + scorecard
    end
    PO->>CEO: approval PR (summary, scorecard, risks, recommendation)
    CEO-->>PO: approve / comment
    PO->>M: write lesson (what CEO liked or rejected, and why)
```

Harness rules:
1. **Task cards**: every job has a written goal, inputs, rubric, budget and "definition of done".
2. **Fresh-context critics**: the critic never sees the worker's reasoning, only the output + evidence.
3. **Hooks are law**: budget, licenses, approval files, banned AI phrases and citations are checked by code, not by asking nicely.
4. **Handoff files**: every run ends by writing `STATE.md` so the next run (or agent) picks up cleanly.
5. **Evals**: every agent has golden test cases; changing its prompt means re-running them.
6. **Escalate, don't loop forever**: 3 failed rounds go to the CEO with both sides' arguments.

---

## 4. Operating rhythm: agents run by *mode*, not all daily

| Agent | Mode | How often | Why |
|---|---|---|---|
| Niche team (Scout, Analyst, Audience, Red Team) | **Project**: deep, one-off | Once, at the start (days of work). Then a **quarterly health check**, or on alarm | A niche is a long-term bet; re-deciding it often is a cost, not a benefit |
| Sub-niche selection | Project | Once, after Gate 1. Reviewed **monthly** with our own analytics | Stable positioning; changes only on evidence |
| Angle & format miner + Outlier Forensics | **Per batch** | Every 2-3 weeks, before each batch of ~10 ideas | We need *fresh ideas* per batch: new outliers, new angles, formats that are starting to work or wear out |
| Radar (lightweight) | **Monitor** | Weekly (cheap scan of ~20 competitor channels) | Catch a competitor's breakout or a trending topic between batches |
| PO digest | Monitor | Daily, only when something changed | Keeps you informed without noise |
| Learning run | Monitor | Weekly, after we publish | Our own analytics → lessons → Format Bible |
| Production crews | On demand | Per batch | Work exists only when a batch is approved |

Pro allows 5 routine runs/day; this plan uses about 1 a day on average.

---|---|---|
| Daily 07:00 (routine) | **Radar**: competitor channels, new outliers, trend spikes in our niche | `knowledge-base/radar/YYYY-MM-DD.md` |
| Daily 19:00 (routine) | **PO digest**: what moved, what's blocked, what needs you | PR / notification |
| Weekly Mon (routine) | **Learning run**: analytics → lessons → playbook updates; policy watch | PR with playbook changes |
| Weekly (routine) | **Idea Bank refill**: 10 new scored ideas | PR for Gate 2 |
| On demand (interactive) | Production sprints: script → pre-prod → post → package | PRs per gate |

Pro allows 5 routine runs/day, so this plan uses 2-3 a day and leaves headroom.

---

## 5. The Studio Hub (inspired by the reference reel)

The reel shows a local "hub" with a load balancer, autoscaler, job queue, live map, per-service
quota analytics, a "real photos only" filter, and a per-video agent board (11 script writers,
voice, images, thumbnails in parallel → editor → QA).

**What we take:**
- One **job queue** with progress, ETA, retry and cancel for every heavy task (downloads, renders, TTS)
- A **resource broker** that spreads work across *our own* legitimate resources (Claude usage
  windows, free API quotas, local CPU) with back-off when a quota is hit
- A **live dashboard**: pipeline board per video, queue, quota bars, health
- **Fan-out/fan-in per stage**: e.g. 3 script angles in parallel → critic picks the best → merge
- **Photo filter**: a vision check that rejects AI renders, screenshots, logos and off-topic images
- **Per-video board**: every video is a card that moves through the stages

**What we don't take:**
- **Rotating dozens of Google/Gemini/Flow accounts** to multiply free tiers. That breaks those
  services' terms and risks bans that could reach the YouTube channel.
- **Batch-producing many long videos at once**. YouTube's inauthentic content policy targets
  mass-produced, repetitive videos. We make 1 strong video a week, not 9 weak ones.

---

## 6. Creative additions (not in the original brief)

1. **Channel Bible**: one document defining the channel's voice, pacing, visual identity, music
   palette and taboo list. Every creative agent obeys it, so the channel feels like one author.
2. **Format Bible**: the winning formats found by Strategy, written as recipes (structure, beat
   timings, hook types, visual rhythm). Scripts and edits must name the recipe they follow.
3. **Viewer Panel**: 3 synthetic personas (e.g. a 38-year-old US history buff, a 26-year-old UK
   commuter, a casual browser) react to the hook and script before you ever see it.
4. **Pre-mortem**: before production, the PO writes "this video flopped because…" and fixes those risks first.
5. **Policy & Rights Officer**: a dedicated compliance agent with veto power; every asset is
   recorded in a license ledger, our defence in any copyright dispute.
6. **CEO taste profile**: every approval and rejection is logged with the reason. Over time agents
   predict what you'll approve, so you spend less time per review.
7. **Analytics flywheel**: after publishing, real retention and CTR data flow back into the
   Format Bible. The system gets smarter from our own results, not only from competitors'.
8. **SHIP / FIX / KILL verdicts** at every gate. Killing a weak idea early is a success.

---

## 7. Build roadmap

| Phase | Build | Ends with |
|---|---|---|
| 0 ✅ | Repo, rulebook, discovery notes, skills catalog | Foundation |
| 1 | Harness: PO + critic, hooks, task cards, STATE.md, evals scaffold, Policy officer | PO's first PR: guardrails doc |
| 2 | **Intelligence**: Niche Scout ⇄ Red Team, `yt_outliers`/`yt_search` tools, Radar routine | **Gate 1: niche chosen** |
| 3 | **Strategy**: Angle Miner + Outlier Forensics (Gemini video watching), Format Bible, Idea Bank | Gate 2: first idea |
| 4 | **Writers' room**: researcher, fact checker, writer, editor (humanizer), viewer panel | Gate 3: first script |
| 5 | Decide production style → Pre-production tools (media search, photo filter, TTS, motion) | Master prompt for video 1 |
| 6 | Post-production + QA (technical gates + watch-through) | Gate 4: first finished video |
| 7 | Packaging crew; Studio Hub dashboard | Title + thumbnail |
| 8 | Publishing + analytics flywheel | Gate 5: first upload, learning loop live |
