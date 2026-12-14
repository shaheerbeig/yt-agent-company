# Scorecard: T-20261214-niche-rules-review — round 1

**Output reviewed:** knowledge-base/playbooks/niche-rules.md   **Critic:** critic   **Date:** 2026-12-14
**Source of truth:** knowledge-base/playbooks/mentor-kb/YouTube_Mentor_Knowledge_Base.txt (KB, line numbers below)
**Credits spent:** 0 (no vidIQ / TubeAlfred / Exa calls). One web search, used to check the July 2026 policy claim.
**Lessons read:** lessons/critic.md and lessons/ceo-taste.md (both still empty).

## Hard gates
| Gate | PASS/FAIL | Evidence |
|------|-----------|----------|
| No rule contradicts CLAUDE.md non-negotiables | PASS (borderline) | No rule says to break a non-negotiable. But §0 "Shorts are discovery only" and §4.4/§5 lean on Shorts proof (Revers Hub, KB l.483-486; Shorts cut-downs KB l.87, l.346) without saying that CLAUDE.md rule 5 / D3 means **no Shorts**. That is a silent conflict (see Fix 4), not a direct contradiction. |
| No number without a source or "our assumption" label | **FAIL** | Unlabelled numbers include: all factor weights (20/15/15/15/10/10/10/5); "vidIQ demand ≥ 40" in H1 (not in the KB as a pass bar, and it contradicts KB l.227); "none >100K = best" plus "vidIQ competition <40" merged into one anchor; "≥3 channels" (the KB says "several", l.164); "count of ≥10×"; "2+ years"; "last 10–15 **long-form**" (the KB says "last 10–15 videos", l.199/l.207); H3 "≥ $3 / < $2" (the KB has no RPM gate, and D5 says "$2–3"). |

## Rubric
| # | Criterion | Score 1-5 | Reason (cite passage / number / source) |
|---|-----------|-----------|------------------------------------------|
| 1 | Faithful to the KB | 3 | The core numbers trace correctly (spot-checks below). Wrong or inflated tags: §3.1 outlier rule is tagged [VERIFIED], but the manual 10–15-median method comes from FacelessCampus/PimpMyViews, which the KB marks INDEX (l.174, l.201). H4/H5 are tagged [OFFICIAL], but the KB says "Policy via secondary summaries — verify… before relying on it" (l.644). H1/H2 are vetoes "[VERIFIED]", but the KB says the OutlierKit author calls them "working rules of thumb, not industry standards" (l.221). That caveat was dropped. |
| 2 | Measurable | 2 | Every gate has dead zones where it neither passes nor fails: H1 500–1,000/month, H2 25–50%, H3 $2–$3. No method or source is given for the search volume itself (see the tool table). RPM has no primary data source (KB l.249, l.866). §6 thresholds rely on impressions, which only Studio / the Analytics API (OAuth) can give, not the Data API key we plan to connect. |
| 3 | Reproducible | 2 | No 1/3/5 anchors for any of the 8 scored factors. No sample definition for H2 (which channels count as "niche channels", how many, how they are found). No rule for turning factor scores into a GO/NO-GO cutoff. H7 ("easily"), H8 and H9 are judgment calls with no test protocol. Two agents would differ. |
| 4 | Policy-safe | 3 | The three July 2026 categories match press coverage (TechCrunch 20 Jul 2026, TechRepublic: the clarification took effect 16 Jul and covers generic/repetitive, off-putting, and AI personas on sensitive topics). But: no official YouTube Help page is cited. "Politics" in H5 shows up in the KB (l.632) but not in the press coverage I found, which lists health, finance, legal and medical. H5 is never applied to the KB's own top pick: "how to actually quit any addiction" (KB l.491) is health advice from an AI narrator. |
| 5 | Fits our constraints | 2 | D1 documentary vs the KB stickman verdict, D3 no Shorts, D12 cadence vs the testing ladder, D9 CEO time, and D7 style-after-niche are mostly unflagged (see the conflict list). §3.4 "two independent sources for every number" cannot be afforded with TubeAlfred at 40/month and Exa agent capped at 0. |
| 6 | Usable | 3 | Compact and well ordered: gates, then factors, then method. A worker could start in one pass. But hidden conflicts and gate dead zones would force the worker to improvise, and there is no per-niche credit budget. |

**Average: 2.5**

## Spot-checks (verified by the critic against the KB)
| # | Claim in niche-rules.md | KB line(s) | Result |
|---|---|---|---|
| 1 | H1: 3+ terms >1,000/month pass; nothing >500 fail | l.239 | MATCH for the OutlierKit numbers. ADDED: "(or vidIQ demand ≥ 40)" is not in the KB, and the KB says vidIQ demand "is relative (0–100), not a monthly search count — never quote it as search volume" (l.227). Using it as an alternative pass for a search-volume gate contradicts the KB. |
| 2 | H2: ≥50% of <20K-sub channels have a ≥3× video; fail <25% | l.215, l.237 | MATCH. The veto is OutlierKit's own rule of thumb (l.221), and that caveat is missing. |
| 3 | §3.1 outlier = views ÷ median of last 10–15 long-form videos, 3× | l.199, l.207, l.217 | MATCH on 3× and the median. "Long-form" is our addition (reasonable, but should be labelled). The tag [VERIFIED] is wrong: the source is INDEX. |
| 4 | §5: psychology RPM $4–10 (2 sources); relationships $3–8 | l.253, l.257, l.730-731 (C6) | MATCH. Note the KB tags these RPMs INDEX (l.70) and l.249 says "YouTube publishes no per-view rate". |
| 5 | §0: YPP 1,000 subs + 8,000 h from 1 Feb 2027, or 20M Shorts views | l.46, l.669 | MATCH. "We will apply after it" overstates it: the KB says "almost certainly", and pending-application handling is unknown (l.56, C11). Fine as a planning assumption, but label it. |
| 6 | §0: budget PKR 5–10k; CEO time 2–3 h weekdays / 4–5 h weekends | l.39-40, l.103 | MATCH with the KB. CONFLICTS with D9 (CEO review 1–2 h/week), and the conflict is unflagged. |
| 7 | §4.4: tattoos vs no tattoos 166K vs 5M | l.514 | MATCH. |
| 8 | H7: dry at 12 / 20 titles; 30–50 ideas | l.172, l.243-245 | MATCH. |
| 9 | H8: skip product reviews, gaming, travel, news, reactions | l.462 | MATCH. This is ShortsCrafter's **stick-figure** format test, now applied as a niche-wide gate. That pre-decides the production style, which D7 says comes after the niche. |
| 10 | §0: "Long-form ≥8 min, mid-roll line", cited "KB §01, §04" | l.543 (§06), l.46 (header) | Number correct, citation wrong: it comes from §06 and the header block, not §01/§04. |
| 11 | H4/H5 policy (web check) | KB l.628-634; TechCrunch / TechRepublic Jul 2026 | Categories confirmed by the press. Not confirmed on an official YouTube page. "Politics" is unconfirmed. |

## Measurability: each metric against the tools we actually have
TubeAlfred = 1 credit/call, 40/month. vidIQ free = 150/month (our cap in ops/budget.json is 120). YouTube Data API = free quota, **key not connected**. Web search = free.

| Metric | TubeAlfred | vidIQ free | YouTube Data API | Web search | Verdict |
|---|---|---|---|---|---|
| H1 search volume (/month) | No. Autocomplete only, and it exposes no volume. | keyword_research gives estimates, costs credits | No search-volume endpoint | Google Trends is relative only | **Single paid source.** The "two sources" rule cannot be met. Budget about N credits per niche, or redefine H1 as autocomplete depth plus a vidIQ volume estimate. |
| H2 small-channel outlier rate | Yes, but about 1 credit per channel (videos list), so about 15–20 credits per niche. Two niches use up the month. | outliers tool costs credits and uses a 5× "usual" baseline (l.209), which is not our metric | **Yes, cheaply**: search.list about 100 units, playlistItems/videos 1 unit each, so about 150 units per niche | n/a | Measurable. **Blocked until the API key is connected.** TubeAlfred is a spot-check only. |
| Competition (top 15 for main terms) | search_query, 1 credit per term (subscriber counts may need a channel lookup) | competition score costs credits; Niche Finder web is free but may not be fetchable by agents | Yes (search.list + channels.list) | n/a | Measurable via the API. |
| H3 / factor RPM | No | earnings estimate is a model and costs credits | **No.** Revenue is only available to the channel owner via the Analytics API. | Secondary articles only (KB l.249, l.866) | **No realistic primary source.** It can only be a labelled secondary estimate. A hard gate on it gives false precision. |
| US/UK pull | Comments, 1 credit per page (language cues only) | No | channel snippet.country (self-declared, weak) | Topic geography | Qualitative only. Needs anchors. |
| Format proof (≥3 channels) | Same data as H2 | — | Same data as H2 | — | Measurable. Reuse the H2 pull. |
| Longevity / evergreen | — | — | — | Trends shape, relative | Qualitative only. Needs anchors. |
| vidIQ Niche Finder bands | — | MCP tools cost credits; web tool "free, no account" (KB l.225, INDEX), agent access unverified | — | — | Uncertain. Verify before relying on it. |
| H7 / H8 / H9 | — | — | — | — | Internal judgment, free. Needs a protocol. |
| §6 impressions thresholds | No | Only if our channel is connected | **No.** Needs Studio / Analytics API OAuth. | — | CEO must read Studio, or M2 must add Analytics OAuth. |
| §3.2 paid-promotion exclusion | Video stats | — | statistics.commentCount | — | Measurable. Define "no comments" (e.g. <0.1% comments/views, our assumption). |

## Conflicts between the KB and our decisions (must appear in niche-rules.md, not only in STATE.md)
1. **D1 documentary 8–20 min vs the KB's #1 verdict, stickman psychology/self-improvement** (KB l.67-72). The KB's proof channels for psychology run mostly **under 8 min** (Psychology Insight 5–8 min, top video 6:48, l.481; StickFigure Explains 6–10 min, l.491) or are **Shorts** (Revers Hub, l.483-486). §5 repeats "CORE NICHE: GO" without saying this proof doesn't carry over to 8–20 min documentary.
2. **D3 / CLAUDE.md rule 5 (no Shorts) vs the KB plan**: "Shorts cut from each long video" (l.87), stickman cadence "+ 2–3 Shorts" (l.346), and baby-dad "Shorts test angle" (l.96). niche-rules §0 says "Shorts are discovery only", which implies we use them.
3. **D12 (3–4 videos/month) vs the KB cadence** of 1/week minimum, 1–3/week (l.346, C12 l.737). This one is flagged as an open question. Good.
4. **D12 vs the testing ladder (§6)**: at 3–4/month, by 5 Mar 2027 we will have at most about 10 published, so "decide at 20–30" and "verdict at 33–50" (KB l.294-310) fall 6–10 months after the 90-day lock. **Unflagged.** The KB's own YPP arithmetic, about 40 videos × 3,000 views for 8,000 h (l.683), gives about 11 months at D12 pace. **Unflagged.**
5. **D9 (CEO review 1–2 h/week) vs the KB's CEO time of 2–3 h weekdays + 4–5 h weekends** (l.40), which §0 and factor "Production fit (CEO hours)" use. **Unflagged.**
6. **D7 (style after niche) vs H8 and §5**, which build stickman/illustration into the gate (KB l.462 is a stick-figure-specific test).
7. **D4/budget**: the KB says PKR 5–10k "covers one paid tool" (l.103). D4 counts Claude Pro (about $20/month, roughly the same as the whole PKR budget) as the base. Whether a $19 tool is still affordable is unresolved and unflagged.
8. **D11 (no fully AI-generated video) vs the KB "AI documentary" workflow** (scene prompts → footage, l.524-525). Not mentioned. The niche team must not count AI-footage producibility under H8.
9. **H5 vs the KB verdict**: self-improvement/addiction topics (l.491) touch health. An AI narrator giving how-to advice there is exactly policy category 3. **Unflagged.**
10. **D13 vs §3.8 "separate research YouTube account"** (KB l.166). It is not quota multiplication, but it is a second Google account. Clarify that it is a CEO-only manual browsing profile, never used for tool quotas or automation.
11. **CLAUDE.md rule 2 lists health/finance/legal, while H5 adds politics.** The stricter rule is fine, but label "politics" as KB-only (press coverage lists health, finance, legal and medical).
12. **D1's "$5–12 documentary RPM"** has no KB source for documentary. The KB's $5–12 is for general US/UK English audiences (l.249). H3 must not reuse it as a niche estimate.

## Fixes required (actionable, ordered by impact)
1. **Close the gate dead zones.** For H1 (500–1,000), H2 (25–50%) and H3 ($2–3), state the verdict in the middle band (e.g. "BORDERLINE → goes to scoring, needs CEO note"). Label the chosen bands [OURS].
2. **Demote RPM from a hard gate to a scored factor with a kill-floor.** Define it as "≥2 secondary estimates via web search, use the conservative low end; gate fails only if every source puts US/UK long-form < $2". Tag every RPM as INDEX/estimate (KB l.249, l.866). State plainly that no primary RPM source exists for other channels.
3. **Remove "(or vidIQ demand ≥ 40)" from H1.** It contradicts KB l.227. Name the H1 data source and cost (vidIQ keyword_research, about X credits per niche) and the fallback (autocomplete depth via TubeAlfred plus a Google Trends shape) for when credits run out.
4. **Add a "Conflicts with our decisions" section** listing items 1–12 above, especially D3 (no Shorts: discount Shorts-only proof), D1 (proof must be ≥8-min long-form), D12 vs the ladder/YPP timeline, and D9 vs CEO hours.
5. **Add 1/3/5 anchors for all 8 scored factors**, plus a final cutoff (e.g. total ≥70 = shortlist), labelled [OURS].
6. **Define the H2 sample protocol**: how channels are found (e.g. the top 3 search terms × top 15 results), N = 15 channels, <20K subs, ≥10 long-form uploads, median of the last 10–15 long-form videos. Data source: YouTube Data API (about 150 units per niche), with TubeAlfred on ≤5 channels as the second source.
7. **Add a per-niche credit budget table** (TubeAlfred, vidIQ, API units). Rewrite §3.4 "two independent sources for every number" to something affordable, e.g. decision-critical numbers only, with the API as primary and TubeAlfred/vidIQ as a spot-check. Drop "Exa" from the example (agent cap 0, and the server is not authorised).
8. **Fix the evidence tags**: §3.1 [VERIFIED] → [INDEX] for the median method (3× is OutlierKit VERIFIED); H4/H5 → "[OFFICIAL per secondary summaries, KB l.644; press-confirmed Jul 2026, official page not yet cited]"; add the OutlierKit "rules of thumb" caveat to H1/H2; fix the §0 citation (§01/§04 → header + §06).
9. **Apply H5 to psychology explicitly**: no addiction, mental-health treatment, medication or therapy how-to advice by an AI narrator. Explanatory/storytelling framing only. Note this on the §5 psychology row.
10. **Label every unsourced number [OURS]**: weights, "≥3 channels", "≥10×", "2+ years", "long-form" in §3.1, the "no comments" paid-promo test (give a numeric threshold).
11. **Make H8 style-neutral** per D7 ("visuals obtainable legally in at least one of: illustration, licensed/public-domain archive, self-made graphics; not fully AI-generated footage per D11"). Keep ShortsCrafter's stick-figure test as a format check, not a niche gate.
12. **§6 ladder**: add that impressions need Studio or Analytics API OAuth (not the Data API key), and restate the ladder in calendar months at D12 pace, or mark it pending the CEO's cadence decision.

## Verdict
FIX: the structure is sound and the core KB numbers are transcribed correctly, but unlabelled numbers fail a hard gate, RPM and search volume have no realistic or affordable data source, there are no scoring anchors, and at least six KB-vs-decision conflicts are hidden.

{"verdict": "FIX", "avg": 2.5, "failed_gates": ["No number is stated without a source or 'our assumption' label"], "round": 1}
