# YouTube Automation Agent Company: Notes, Round 1
_Date: 2026-12-06. Status: understanding + research. Nothing built yet._

## 1. What I understood (restated)
Owner (you) → **Product Owner agent (PO)** → specialist agents, in a strict pipeline:

| # | Agent | Input | Output | Gate / guardrail |
|---|-------|-------|--------|------------------|
| 0 | **You (CEO)** | idea, rules, dos/don'ts, end goal | brief | final say |
| 1 | **Product Owner** | your brief | PRD, knowledge base (md), workflow diagrams, timelines, task assignments | asks you questions BEFORE work; checks policy/legal |
| 2 | **Niche Finder** | PO brief + niche guardrails | ranked niche list (Excel/doc) | high RPM, high engagement, enough demand |
| 3 | **Niche Validator** | niche list | pass/fail + evidence per niche | independent tests; Finder should be good enough that few get rejected |
| 4A | **Sub-niche & Angle Miner** | validated niche | sub-niches → angles → formats → example videos | competition OK, saturation NOT OK; room for newcomers |
| 4B | **Outlier Analyst** | angles/formats + videos | "why it went viral" breakdown (hook, pacing, visuals, audio, structure) | must actually watch/listen, not only read metadata |
| 5 | **Script Writer** | 4A+4B findings | full script, human-sounding | no AI slop phrases |
| 6 | **Production crew** (director, character, lighting, motion, sound) | script | **Master Prompt** = script + characters + frames + sound + background per scene | one consistent "bible" |
| 7 | **Video Generation crew** | master prompt | clips → assembled video | continuity: story, characters, physics (no hand-through-door errors), no bad cuts |
| 8 | **QA / Critic** | finished video + winning reference videos | issues list + verdict (pass / send back) | loops back to step 7 until it passes |
| 9 | **Title crew** | working titles from 4A/4B | titles based on real proven patterns | not generic AI titles |
| 10 | **Thumbnail designer** | title + winning thumbnails | thumbnail | Photoshop / Canva / AI image |

Tools you named: Photoshop, Canva, vidIQ, plus whatever I recommend.

## 2. Research findings
### Orchestration
- Claude Agent SDK / Claude Code **subagents**: each agent = a markdown file with its own system prompt, tools, and guardrails. The PO acts as orchestrator and delegates through the Agent tool.
- One reported limit: subagents may not be able to spawn their own subagents. So "teams inside teams" (step 6 and 7 crews) should be coordinated by the PO, or run as separate pipeline stages, not nested.
- Memory / knowledge base = a folder of md files (+ sheets) that every agent reads and the PO owns.

### vidIQ is ALREADY CONNECTED in this session (big deal)
Tools available that map almost 1:1 to your agents:
- Niche Finder / Validator: `keyword_research`, `trending_videos`, `trend_categories`, `channel_search`, `similar_channels`, `earnings_calculate`, `video_earnings_estimate` (RPM proxy), `youtube_video_idea`
- Sub-niche + Outliers (4A): `outliers`, `youtube_search`, `channel_videos`, `list_competitors`
- Video watcher (4B): **`video_watch`**, `video_transcript`, `video_comments`, `comment_insights`
- Script: `before_scripts_outlines_and_edits`
- Video gen: `generate_video` (MiniMax H3, Veo 3.1, Seedance 2/2.5, Wan 3), `voiceover_generate`, `generate_music`, `sound_effect_generate`, `compose`, `find_broll`, `motion_graphics`
- Titles / thumbnails: `generate_titles`, `score_title`, `title_thumbnail_wins`, `generate_thumbnail`, `score_thumbnail`, `similar_thumbnails`, `refine_thumbnail`
- Publishing: `video_upload`, `update_video`, A/B test tools
- Most generation tools **cost vidIQ credits**, so the budget has to be a guardrail.

### Video understanding (4B and QA)
- vidIQ `video_watch` + transcript is the first option.
- Backup / deeper option: the Gemini API takes a public YouTube URL directly and analyzes audio and visuals with timestamps. Useful for frame-level QA (physics errors, bad cuts).

### Video generation (2026 landscape)
- No single best model. For character consistency: Seedance 2.x/2.5 and Kling 3.0 (multi-reference), Veo 3.1 (quality + native audio), Runway Gen-4.x (reference locking).
- Consistency method that works: a character "bible" → reference images → feed the same references to every scene (vidIQ `ingredients` supports up to 9 references on Seedance/MiniMax).

### POLICY: biggest risk to the whole project
- YouTube's "inauthentic content" monetization policy (clarified July 2026, in effect July 16, 2026) demonetizes:
  1. generic / repetitive mass-produced AI or template videos
  2. stitched AI clips with no clear narrative, or misleading realistic fakes
  3. AI personas giving health / finance / legal advice
- AI-assisted is fine IF each video adds unique value. => The PO's guardrails must enforce: real narrative, originality, a human creative layer, no sensitive-topic AI experts, AI disclosure where required.
- This also affects niche choice: some "high RPM" niches (finance, health) are the riskiest for AI channels.

## 3. Open questions for you (see chat)
