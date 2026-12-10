# Skills, plugins & repos catalog
_Research date: 2026-12-10. Licenses checked from each repo's LICENSE/README; code NOT yet audited._

Legend: **ADOPT** = vet and copy into `.claude/skills/` · **REFERENCE** = study and borrow ideas, don't install · **AVOID** = don't use

## 1. Already installed (plugins)
| Plugin | Use in our company | Note |
|---|---|---|
| TubeAlfred YouTube | Niche Finder, Validator, Angle Miner: channels, competitors, comments, keyword ideas, SEO audit | Needs sign-in authorisation before it works |
| YouTube Transcriber | Outlier Analyst: free transcripts | Works without a key |
| Image Deep Research | Archive/visual researcher: licensed images (Wikimedia, Met, Openverse) with license kept | Key for copyright safety |
| Exa Deep Research | All research agents: deeper web search | May need sign-in |
| vidIQ (connector) | Outliers, keyword research, video watch, titles, thumbnails | Free plan: 150 credits/month |

## 2. YouTube-specific skill packs
| Repo | License | What's good | Verdict |
|---|---|---|---|
| [ravsau/youtuber-skills](https://github.com/ravsau/youtuber-skills) | MIT | Built on MrBeast / Paddy Galloway / George Blackman techniques. `youtube-outliers`, `youtube-packaging` (title + thumbnail pairs, scored), `youtube-virality-gate` (8 gates → SHIP / FIX / KILL), `youtube-lane` (60-day kill test). Each SKILL.md < 100 lines | **ADOPT**: Angle Miner, Title crew, final gate |
| [AgriciDaniel/claude-youtube](https://github.com/agricidaniel/claude-youtube) | MIT | 14 sub-skills, 9 reference guides (algorithm guide, benchmarks), competitor analysis with 4 parallel agents, retention-engineered scripts | **ADOPT** reference guides → `knowledge-base/playbooks/` |
| [roeea2/faceless-youtube-video-creation](https://github.com/roeea2/faceless-youtube-video-creation) | MIT | The Johnny Harris / RealLifeLore video-essay format: researched script, Whisper timestamps, one image per beat, FFmpeg stitch, upload | **ADOPT** if we choose the illustrated style (option C) |
| [summitsingh/ai-video-factory](https://github.com/summitsingh/ai-video-factory) | MIT | Closest to our documentary plan (option B): citation URLs verified (HTTP 200), stock footage first (Pexels/Pixabay/NASA), AI only for impossible shots, karaoke captions, -16 LUFS mix, **automated QC gate** (dark frames, silence, runtime drift), formats like `history_reconstruction`, `mystery_deep_dive` | **ADOPT** as the base of the production + QA crew (adapt to Claude) |
| [zentesimal/faceless-youtube-video-creator-skill](https://github.com/zentesimal/faceless-youtube-video-creator-skill) | MIT | Whole video locally: script, voice, animated slides, subtitles, chapters, A/B thumbnails | **REFERENCE** |
| [kamalammouri/faceless-video-skills](https://github.com/kamalammouri/faceless-video-skills) | ? | Script → image list → slideshow, publication sheet | **REFERENCE** |
| [amitbasnak500/youtube-claude-skills](https://github.com/amitbasnak500/youtube-claude-skills) | ? | YouTube API channel management, thumbnail upload | **REFERENCE** (later, for publishing) |
| [Aryanch1/YouTube-Agent-Skill](https://github.com/Aryanch1/YouTube-Agent-Skill) | **Commercial, paid** | 32 skills | **AVOID** (license forbids sharing; don't copy) |

## 3. Video production engines
| Repo | License | What's good | Verdict |
|---|---|---|---|
| [calesthio/OpenMontage](https://github.com/calesthio/OpenMontage) | **AGPL-3.0** | Agentic video studio, 12 pipelines incl. **documentary montage** built from Archive.org / NASA / Wikimedia with CLIP search; free path = Piper TTS + FFmpeg + Remotion; budget caps (observe / warn / cap) | **REFERENCE** first. AGPL is fine for private use, but its terms bite if we ever distribute it |
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | official | Remotion best practices (video as code: maps, timelines, motion graphics) | **ADOPT** |
| [digitalsamba/claude-code-video-toolkit](https://github.com/digitalsamba/claude-code-video-toolkit) | MIT (reported) | FFmpeg, Remotion, Manim skills | **ADOPT** the FFmpeg skill |
| [Bomx/OpenVideo](https://github.com/Bomx/OpenVideo) | ? | FFmpeg recipes, captions, QC | **REFERENCE** |

## 4. Agent-team templates (roles to borrow from)
| Repo | Roles worth borrowing |
|---|---|
| [VoltAgent/awesome-claude-code-subagents](https://github.com/VoltAgent/awesome-claude-code-subagents) | `product-manager`, `research-analyst`, **`content-quality-editor` (strips AI-sounding writing)**, `motion-director`, `content-marketer` |
| [rshah515/claude-code-subagents](https://github.com/rshah515/claude-code-subagents) | `product-manager`, `video-ads-expert` |
| [anthropics/skills](https://github.com/anthropics/skills) | `skill-creator` (to build and test our own skills), `xlsx`, `docx`, `pdf` |

No public "documentary director" or "video editor" agent of good quality was found, so we write those ourselves from expert playbooks.

## 5. Directories to mine later
[ComposioHQ/awesome-claude-skills](https://awesome.ecosyste.ms/lists/composiohq%2Fawesome-claude-skills) · [travisvn/awesome-claude-skills](https://github.com/travisvn/awesome-claude-skills) · [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) · [jqueryscript/awesome-claude-code](https://github.com/jqueryscript/awesome-claude-code)

## 6. Free in-house tools
yt-dlp (metadata, downloads for analysis) · youtube-transcript-api · faster-whisper (captions) · Kokoro / Piper (free TTS) · FFmpeg · Remotion

## Vetting rule
Before anything goes into `.claude/skills/`, an agent reads every file it contains: scripts can run code.
Copy only what we use, keep the original LICENSE next to it, and note the source commit.
