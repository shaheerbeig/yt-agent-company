# Skills round 2: research, validation and repetitive work
_2026-12-14. Complements `skills-catalog.md`. Licenses and code still to be checked before install._

## A. Built into Claude Code (free, no install)
| Built-in | Use in our company |
|---|---|
| **Subagents** (`.claude/agents/*.md`) | Every department worker and critic |
| **Explore** agent | Fast read-only sweeps of our own knowledge base |
| **Plan** agent | PO's planning and pre-mortems |
| **general-purpose** agent | Ad-hoc research tasks the PO delegates |
| **Agent teams** (experimental) | Live debates: Niche Scout vs Red Team, Writer vs Viewer Panel |
| **Hooks** | Hard guardrails: budget, licenses, approval files, banned phrases |
| **Routines** (scheduled cloud runs) | Radar, digest, learning run, idea refill |
| **Skill: deep-research** | Multi-source research reports (uses parallel subagents) |
| **Skill: skill-creator** | Build and *test* our own skills with evals |
| **Skills: xlsx / docx / pdf** | Niche scorecards (Excel), reports for the CEO |
| **web-fetch / WebSearch / headless browser** | Reading public pages |

## B. Plugins (Anthropic directory)
| Plugin | Status | Use |
|---|---|---|
| TubeAlfred YouTube | Installed, **needs sign-in** | Channel inventories, competitor comparison, comments, keyword ideas |
| Exa Deep Research | Installed, **needs sign-in** | Deep web research |
| YouTube Transcriber | Installed | Transcripts for Outlier Forensics |
| Image Deep Research | Installed | Licensed images + moodboards for Director and Archive Researcher |
| **Research Desk** | Suggested | `llm-council` (judged second opinions), `decision-matrix` (weighted niche scoring), `citation-check` (are references real?) → Red Team + Fact Checker |
| **market-researcher** (Anthropic) | Suggested | `competitive-analysis`, `sector-overview` → Niche Scout |

## C. Open-source skills to vet
| Skill | Repo | For which agent |
|---|---|---|
| **humanizer**: removes 24 AI-writing patterns (based on Wikipedia's "Signs of AI writing"), MIT | [blader/humanizer](https://github.com/c-b-g-m/blader-humanizer) | Script Editor |
| **fact-check**: verifies claims against primary sources, parallel verification waves | [Jamie-BitFlight/claude_skills](https://skills.sh/jamie-bitflight/claude_skills/fact-check) | Fact Checker |
| **fact-check**: does the cited source actually support the claim? | scdenney/open-science-skills | Fact Checker |
| Outlier maths (views ÷ channel median of the same format) | [bangermap-mcp](https://socket.dev/npm/package/bangermap-mcp), [mutube](https://pypi.org/project/mutube/) | Reference for our own `tools/yt_outliers.py` |
| youtube-outliers, packaging, virality-gate (MIT) | ravsau/youtuber-skills | Angle Miner, Title crew, gates |
| Documentary pipeline + QC gate (MIT) | summitsingh/ai-video-factory | Pre/post-production, QA |

## D. Agent → skill map
| Agent | Main skills/tools |
|---|---|
| Product Owner | Plan agent, deep-research, xlsx/docx, decision-matrix |
| Niche Scout | vidIQ, TubeAlfred, `yt_search` + `yt_outliers` (own), market-researcher, Exa |
| Red Team validator | llm-council, decision-matrix, citation-check, vidIQ earnings estimate |
| Angle Miner (A) | youtube-outliers, TubeAlfred competitor, keyword ideas |
| Outlier Forensics (B) | YouTube Transcriber, Gemini video watching, vidIQ video_watch, comment sentiment |
| Researcher / Fact Checker | deep-research, fact-check, citation-check, Exa |
| Script Writer / Editor | Format Bible, humanizer, retention playbook |
| Viewer Panel | personas file + llm-council |
| Director / Archive | Image Deep Research, media_search (own), photo_filter (own) |
| Motion / Assembly | Remotion skills, FFmpeg skill |
| QA | qc_checks (own), Gemini watch-through, comparison with Format Bible |
| Title / Thumbnail | youtube-packaging, vidIQ score_title / score_thumbnail, Canva |
