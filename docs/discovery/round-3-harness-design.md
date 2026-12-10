# Round 3: Harness design + capability list (2026-12-10)

## Owner's answers
- Production style (archival / illustrated / AI): decide AFTER the niche and sub-niche are chosen.
- GitHub: owner has an account; the repo must be PRIVATE.
- Review time: 1-2 hours/week.
- Owner wants proactive agents with real creative judgment (PO / director / editor level), not ones that wait for instructions.
- Owner wants a real HARNESS: collaboration, critique loops, thinking, tool use, guardrails, not single-pass input->output.

## Blocker
- gh token in this session is invalid. The owner must (re)connect GitHub at claude.ai/connect-github, create an EMPTY private repo, and tell me its name; then I attach it with add_repo.

## Harness design (proposed)
1. ORCHESTRATOR (Product Owner): plans, keeps STATE.md + task board, delegates, assembles approval packets.
2. WORKER + CRITIC PAIRS (Anthropic's planner/generator/evaluator pattern): every worker gets a separate critic with a scoring rubric. Loop until score >= threshold or max 3 rounds; then escalate to the owner.
   Agents grade their own work too generously, so the critic must be a separate agent.
3. ADVERSARIAL PAIRS: Niche Finder vs Validator (red team); Script Writer vs Editor vs "Skeptical US viewer"; Video crew vs QA.
4. HOOKS = hard guardrails in code, not prompts: no publish without an approval file; credit-budget check before paid tool calls; banned "AI-slop" phrase linter on scripts; source/citation check.
5. MEMORY: knowledge base, per-agent lessons.md, handoff files between runs (long-running-agent pattern).
6. EVALS: golden test cases per agent before it goes live; re-run after every change to its prompt.
7. THINKING / MODEL TIERS: deep thinking for PO, validator, script, QA; cheaper/faster models for crawling and data collection.
8. TWO MODES: interactive working sessions with the owner (agent teams, where teammates message and challenge each other; experimental, 3-4x tokens), and autonomous routines (cloud, 5/day on Pro) that end in PRs.

## Capability shopping list
Owner actions:
- Reconnect GitHub + create private repo.
- Install plugins: TubeAlfred YouTube, YouTube Transcriber, Image Deep Research (licensed archival images), optionally Exa Deep Research.
- Free API keys (later, via secure credential form, never in chat): YouTube Data API v3, Gemini API (video understanding), Pexels, Pixabay.
- Personal skills: channels/videos/scripts the owner loves and hates, the owner's rules, personal taste.
Repos/skills to vet and vendor into the repo (read before installing; skills can run code):
- anthropics/skills (skill-creator, xlsx, docx, pdf)
- remotion-dev/skills (remotion-best-practices)
- digitalsamba/claude-code-video-toolkit (ffmpeg, remotion, manim)
- calesthio/openmontage (cherry-pick)
- yt-dlp, youtube-transcript-api, faster-whisper, Kokoro TTS (in-house tools)
