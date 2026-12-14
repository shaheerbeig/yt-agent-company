# Niche validation: 7 shortlisted niches vs hard YouTube data
_Niche Validator (sceptical analyst + red team), 2026-12-14. Input: `2026-12-14-niche-longlist.md/.json`. For the critic, then the CEO's niche gate. Nothing here is approved._

## How the numbers were made (read this first)

- **[M-yt]** = measured with `tools/yt_outliers.py search "<query>" -n 25`, run 2026-12-14. 4 viewer-style queries per niche, 28 searches in all. Long-form = 8+ min. Outlier = views / channel median of its last 15 long videos. Results were de-duplicated by URL across a niche's 4 queries. Raw files: `/tmp/claude-0/s/727521284043/scratchpad/val/<id>-<n>.json` (scratch, not kept).
- **"Cleaned"** = the same data after removing results that a new faceless channel cannot copy: film re-uploads, licensed TV re-uploads (Banijay/"I Shouldn't Be Alive", "Seconds From Disaster", "Modern Marvels", History Channel), distributor archives (Get.factual / Get.history), TEDx, news stations, non-English and off-topic results (for example Sega Saturn under "why saturn failed"). These cuts are my judgment **[est.]**; the list of channels removed is in each section.
- **Small-channel breakout** = a long video at 3x+ on a channel whose median is under 20K views.
- **Big-channel view share** = share of all long-form result views that went to channels with a median of 100K+ **[M-yt]**.
- **Recency** = publish dates of the top 7 small-channel outliers per niche, **[M-ta]** = measured with TubeAlfred `youtube_videos_batch`, 2026-12-14. "Recent" = published on or after 2025-12-14.
- **vidIQ** = **[M-vq]** `vidiq_keyword_research`, research mode, country US, 2026-12-14. Volume and competition are vidIQ 0-100 scores (competition: lower = easier). One seed keyword per niche.
- **Limits.** The search tool returns YouTube's top ~25, so this is a sample, not a census. The outlier ratio flatters channels with tiny medians (a 2,000-view video on a 28-median channel reads as 70x). Tool rows are sorted by outlier, not by search rank, so I could not measure "who holds positions 1-5".
- **YouTube Data API:** tried once (`curl .../youtube/v3/search`) and got **HTTP 403 PERMISSION_DENIED**, so it was skipped.

## Comparison table

| Niche | Small-channel breakouts (cleaned: videos / channels) | 3x+ outlier rate, long-form (raw → cleaned) | vidIQ seed: volume / competition / US searches per month | Saturation (big-channel view share; channels with a 100K+ median) | Recency of the top small hits | Verdict |
|---|---|---|---|---|---|---|
| **Forgotten everyday America 1950s-80s** (boomer-nostalgia) | **38 / 26** | 0.69 → 0.69 | "1970s nostalgia" 75 / **28** / 5.7K; growth +49.5% | **Low: 12%**; 5 | 2 of 7 recent (Jan 2026, Oct 2026) | **GO** (medium-high) |
| **Dead car brands** (dead-car-brands) | **23 / 19** | 0.50 → 0.47 | "dead car brands" 60 / 38 / n/a (11K worldwide) | Medium: 59%; 14 (Donut, Clarkson) | 3 of 5 on-topic recent | **GO** (medium) |
| **Rise-and-fall of US/UK brands** (biz-collapse) | 15 / 13 | 0.50 → 0.49 | "rise and fall of" 96 / **72** / 322K | **High: 87%**; 27 | **5 of 7 recent** | **GO** (medium) |
| True survival stories (survival-true) | 11 / 10 | 0.63 → 0.52 | "survival story" 91 / 58 / 123K | **Very high: 95%**; 35 (MrBeast, Outdoor Boys) | 1 of 4 real docs recent (but 458K in 7 days) | **MAYBE** (medium) |
| Declassified Cold War (cold-war) | 14 / 13 | 0.49 → 0.44 | "cold war documentary" 78 / 53 / 10.8K; "cold war secrets" −49%, "cold war spies" −48% | High: 71%; 21 | 3 of 7 recent (1 is a re-upload) | **MAYBE** (low-medium) |
| Industrial & engineering disasters (industrial-disasters) | 10 / 9 | 0.47 → 0.42 | "industrial disaster" 66 / 51 / n/a (27K worldwide) | High: 81%; 26 (Practical Engineering, Plainly Difficult) | 2 of 7 recent | **MAYBE** (medium) |
| Stickman psychology (stickman-psych) | **39 / 26** | **0.81** → 0.81 | "psychology of people who" 96 / 52 / 173K; top markets PK 21%, IN 17%, US 7% | Low: 15%; 4 | 4 of 7 recent | **NO** (medium-high) |

All numbers in the table are measured ([M-yt], [M-vq], [M-ta], 2026-12-14) except the cleaning cuts, which are my judgment.

---

## 1. Forgotten everyday America 1950s-80s (boomer-nostalgia): GO, medium-high confidence

**Why GO in one line:** it has the most small-channel breakouts of any policy-safe niche (26 channels), and the least big-channel crowding (12% of views).

**Queries [M-yt]:** "forgotten things from the 1970s" (23 results, 23 long, 21 at 3x+, rate 0.91), "what happened to drive in theaters" (25/19/6, 0.32), "life in the 1960s america" (25/20/16, 0.80), "forgotten stores from the 70s" (23/22/16, 0.73).

**Evidence**
- 78 unique long videos; 54 at 3x+ (0.69). 39 small-channel 3x+ videos from 27 channels (cleaned 38/26, after removing The History Zone, which re-uploads archive film) [M-yt].
- Only 5 channels with a 100K+ median appear (The History Lounge, WhoRemembers?, Vox), with 12% of views [M-yt].
- vidIQ [M-vq]: "1970s nostalgia" volume 75, **competition 28**, 110K searches a month worldwide (5.7K US), **+49.5% growth**. "growing up in the 70s" +97.4%, "70s memories" +46.3%. Searchers are spread widely (VN, PK, BR also appear), so US share needs watching.
- A UK version also works: Dear Old Blighty, '100 Forgotten Memories of Life in 1970s Britain', 578K views, 165x (median 3.5K) [M-yt] https://www.youtube.com/watch?v=5Ne5WQCcJfs

**Top outliers** [M-yt; dates M-ta]
| Video | Channel (median) | Views | Outlier | Published |
|---|---|---|---|---|
| [Forgotten Restaurants From The 1970s, We Want Back!](https://www.youtube.com/watch?v=dZLdey9V3qo) | American Memory (902) | 2.17M | 2,404x | 2024-05-19 |
| [What Grocery Shopping Was Like in 1970s America](https://www.youtube.com/watch?v=Fu4nbWveHYw) | Vintage States (321) | 189K | 588x | 2026-01-18 |
| [100 Things From 1970s America We'll Never See Again](https://www.youtube.com/watch?v=1T6kKR6jYWg) | Lost America (1.6K) | 457K | 286x | 2026-10-13 |
| [Back in the 1960s… 100 Things We'll Never See Again](https://www.youtube.com/watch?v=FBuc9RY10zo) | Back to Yesterday (4.6K) | 1.48M | 322x | 2025-08-25 |
| [You Won't Believe the ILLEGAL Things People Did in the 1970s](https://www.youtube.com/watch?v=Gg01JBK9E58) | Back to Yesterday (4.6K) | 1.19M | 259x | 2025-07-25 |
| [What Happened to Drive-In Movie Theaters?](https://www.youtube.com/watch?v=RYI36F5aOec) | America's Forgotten Roads (273) | 25K | 92x | not checked |

**Red team (the strongest case for failure):** This is the most template-farmed format on YouTube right now. Most breakouts are "100 Things We'll Never See Again" slideshows on channels with medians of 300-1,600, which means one lucky video and nothing else. That is exactly the "mass-produced, repetitive" pattern the July 2026 inauthentic-content clarification demonetises. A new channel that copies the listicle shape risks being refused at the YPP review, and a channel that does not copy it is betting that viewers 50+ will choose a slower single-subject documentary over a 60-minute nostalgia slideshow. Second risk: photos from 1965-89 are mostly still in copyright (unlike pre-1964 non-renewed works), so the visuals that make these videos work are hard to licence.

**Mitigation:** single-subject archival documentaries (one store, one chain, one ritual), with real sources (Sears catalogues, LOC/NARA, pre-1964 public-domain film, Prelinger), and our own narration voice. No 100-item lists.

**3 first-video ideas** (topic and angle copied from a proven outlier, not its title)
1. **A walk through a 1970s American supermarket: prices, brands, checkout, rules.** Copies Vintage States, grocery shopping in 1970s America, 589x, Jan 2026.
2. **The 1970s restaurant chains Americans still miss, and why each one died** (Howard Johnson's, Burger Chef, Sambo's): fewer chains, more depth. Copies American Memory, forgotten 1970s restaurants, 2,404x.
3. **How America lost its drive-in theatres** (from about 4,000 at the peak to a few hundred). Copies America's Forgotten Roads, 92x on a 273 median.

---

## 2. Dead car brands & automotive business failures (dead-car-brands): GO, medium confidence

**Why GO in one line:** 19 small channels broke out, the recent hits are fresh (Dec 2025 to Sep 2026), and the RPM band is the best of the seven. Head-term search volume is small, though.

**Queries [M-yt]:** "what happened to pontiac" (24/19/9, 0.47), "dead car brands" (25/20/8, 0.40), "why saturn failed" (24/21/11, 0.52; polluted by Sega Saturn), "british leyland what went wrong" (25/23/13, 0.57).

**Evidence**
- 82 unique long; 41 at 3x+. Cleaned (Sega videos and Thames TV archive removed): 37/78 = 0.47; 23 small-channel 3x+ videos from 19 channels [M-yt].
- Big channels: Donut (826K median), Iain P./Clarkson (1.2M), Regular Car Reviews (99K) take 59% of views, the second-lowest share here [M-yt]. Donut has already covered Pontiac and Saturn.
- vidIQ [M-vq]: "dead car brands" volume 60, competition 38, about 11K searches a month worldwide; no US figure. Most long-tail variants are under 750. "american car brands" +36%. **Demand sits in brand-specific searches** ("what happened to pontiac" gave 9 outliers), not in the category term.

**Top outliers** [M-yt; dates M-ta]
| Video | Channel (median) | Views | Outlier | Published |
|---|---|---|---|---|
| [Why GM Had to Kill Off Pontiac](https://www.youtube.com/watch?v=gaPCxv3btXM) | Heavy Signal Business (980) | 194K | 198x | 2025-12-14 |
| [What Happened to Leyland Tractors? Britain's Failed Farming Empire](https://www.youtube.com/watch?v=LSTUAzHmDkU) | Forgotten British Engineering (290) | 42K | 145x | 2026-09-05 |
| [Why Saturn Failed: GM's Moonshot Brand That Vanished in 20 Years](https://www.youtube.com/watch?v=zqi-PJTzFYs) | King of Classic Cars (1.3K) | 77K | 59x | 2026-01-19 |
| [Death of the UK Car Industry - Part 1: BMC](https://www.youtube.com/watch?v=a2RQzuzzR9g) | Ruairidh MacVeigh (15K) | 497K | 33x | 2023-03-25 |
| [How Just One Man Destroyed The British Car In 1968](https://www.youtube.com/watch?v=QfkXDUaESQ0) | METTLE (6.6K) | 107K | 16x | not checked |
| [What REALLY Happened to Pontiac?](https://www.youtube.com/watch?v=Pkq7CJdUlHw) | America Before (1.1K) | 18K | 16x | not checked |

**Red team:** The visuals are the problem. A car story needs the cars, and nearly all period press photos, adverts and factory footage belong to GM/Stellantis/BMW or to photo agencies. A faceless channel ends up with the same 20 Wikimedia images, or with AI-generated "cars" that enthusiasts will mock in the comments and that fit badly with the "unique value" test. On top of that, the head term is small (about 11K a month), and Donut, RCR and Clarkson already own the big brands (Pontiac, Saturn, British Leyland), so the channel has to live on the long tail of each brand.

**3 first-video ideas**
1. **Why GM itself killed Pontiac: the boardroom decisions of 2008-09, not "bad cars".** Copies Heavy Signal Business, 198x, Dec 2025.
2. **Saturn: GM's "different kind of car company" experiment, and how GM strangled it.** Copies King of Classic Cars, 59x, Jan 2026.
3. **The forgotten side of a famous British failure**, e.g. what happened to Leyland's truck and bus divisions, or to Triumph. Copies Forgotten British Engineering on Leyland Tractors, 145x, Sep 2026.

---

## 3. Rise-and-fall of forgotten US/UK brands (biz-collapse): GO, medium confidence

**Why GO in one line:** the hits are the freshest of any niche (5 of the top 7 small-channel outliers are from 2026), but the search space is crowded and the competition score is high.

**Queries [M-yt]:** "rise and fall of company documentary" (24/24/15, 0.62), "what happened to toys r us" (24/17/8, 0.47), "why sears failed" (25/20/8, 0.40), "companies that disappeared" (23/19/9, 0.47).

**Evidence**
- 80 unique long; 40 at 3x+. Cleaned (German-language channels removed): 38/78 = 0.49; 15 small-channel 3x+ videos from 13 channels [M-yt].
- **Saturation is high:** 27 channels with a 100K+ median (FRONTLINE, Bloomberg Originals, Defunctland, Company Man and similar) take **87% of views** [M-yt].
- vidIQ [M-vq]: "rise and fall of" volume 96, **competition 72** (the hardest of the seven), 2.8M a month worldwide, 322K US. Related: "business breakdown" volume 79 with **competition 24**, which is an easier long-tail entry.
- Toys R Us is already over-served: 4 small channels covered it in 2026 alone (Lost STEM America, After The Brand, History in the Dark, plus a German channel) [M-yt/M-ta].

**Top outliers** [M-yt; dates M-ta]
| Video | Channel (median) | Views | Outlier | Published |
|---|---|---|---|---|
| [The Rise and Fall of the Mail Order Giants](https://www.youtube.com/watch?v=J5Rh0qlcp4g) | WTTW (1.3K; a PBS station, so not a true small creator) | 2.12M | 1,633x | 2023-12-18 |
| [The Decline Of Sears And Kmart... Wait, But Why?](https://www.youtube.com/watch?v=a90y9ROiyiA) | Business Empires (663) | 94K | 141x | 2023-10-10 |
| [30 American Companies That Made Products That Lasted 50 Years, Then Vanished](https://www.youtube.com/watch?v=Stdfs-MLcyw) | When America Made Everything (6.1K) | 704K | 115x | 2026-09-14 |
| [The Rise and Fall of Nokia](https://www.youtube.com/watch?v=RXyMucnEce8) | Tech District (4.8K) | 455K | 95x | 2026-07-27 |
| [The Rise and Ruin of the Coca-Cola Family](https://www.youtube.com/watch?v=a2BLqQn_0M0) | Old Money Dynasty (14K) | 855K | 61x | 2026-03-02 |
| [The Rise and Fall (and Rise Again) of Toys R Us](https://www.youtube.com/watch?v=BysWTb0bqrI) | After The Brand (1.4K) | 68K | 49x | 2026-10-13 |

**Red team:** We would be the sixth voice on every obvious story. The "rise and fall" keyword is the most contested in this set (competition 72), and the big names (Bloomberg, FRONTLINE, Company Man, Modern MBA) rank for the famous brands for years. The obscure brands that small channels can win have, by definition, small audiences, so a 3-4-videos-a-month channel could spend its 90-day lock collecting 2-5K-view videos. Finance-adjacent "why it went bankrupt" scripts also need care: they must stay history, not investment commentary from an AI voice.

**3 first-video ideas**
1. **Montgomery Ward: the company that invented mail order, then died twice.** Copies WTTW's mail-order giants, 1,633x, reframed as a single brand.
2. **Sears and Kmart: how a 2005 merger finished off two American giants.** Copies Business Empires, 141x, with a deeper source base (SEC filings, court records).
3. **One built-to-last American manufacturer that vanished**, e.g. a deep single-company version of the "lasted 50 years, then vanished" angle. Copies When America Made Everything, 115x, Sep 2026.

---

## 4. True survival & expedition stories (survival-true): MAYBE, medium confidence

**Why MAYBE in one line:** the raw numbers look great, but most of them are licensed TV re-uploads and movies; once cleaned, only 10 real small channels remain, and the query space is dominated by MrBeast and Outdoor Boys.

**Queries [M-yt]:** "true survival story documentary" (25/25/20, 0.80), "stranded in the arctic survival" (25/22/9, 0.41), "lost at sea survival story" (25/25/17, 0.68), "plane crash survivors jungle" (25/18/11, 0.61).

**Evidence**
- 90 unique long; 57 at 3x+ (0.63 raw). **23 results removed** in cleaning (movie uploads such as mOjakE Tv and Bigtime Free Movies; Banijay and "I Shouldn't Be Alive" TV re-uploads; Wonder; Documentary Vault). Cleaned: 35/67 = 0.52; only 11 small-channel 3x+ videos from 10 channels [M-yt].
- Big channels take **95% of views** (MrBeast 156M, Outdoor Boys 3 videos of 48-79M) [M-yt]. Those are a different genre (bushcraft and challenges), but they occupy the "stranded/survival" search space.
- vidIQ [M-vq]: "survival story" volume 91, competition 58, 123K US a month; daily searches −41% on the latest day. "animated survival story" volume 80, **competition 22**, with the US as the top market. That is a better-fitting entry keyword for a faceless illustrated channel.
- Strongest real signal: JustTheJay, [How 2 Men Survived an Arctic Winter Under a Roof of Walrus Skin](https://www.youtube.com/watch?v=KtHsFxp6s5c), **459K views, 153x (median 3K), published 2026-12-07** [M-yt/M-ta]. That is a hit inside its first week.
- Also: The Long Wait, [He Survived 133 Days Alone on a Tiny Raft](https://www.youtube.com/watch?v=vz0dSvgCszk), 118K, 79x (median 1.5K), date not checked [M-yt].

**Red team:** Our competitors here are not creators; they are TV catalogues. Banijay is uploading full "I Shouldn't Be Alive" episodes (each 450-970K views, 60-1,100x on its channels) with real re-enactment footage, for free. A faceless channel built from 3 archival photos and a diary is competing against professional re-enactment TV at the same price (zero). And historical survival stories rely on a small set of famous cases (Shackleton, Karluk, Koepcke) that are already well covered.

**3 first-video ideas**
1. **The Karluk: the 1914 Arctic shipwreck survivors who waited on Wrangel Island.** Copies JustTheJay's arctic winter survival story, 153x, Dec 2026 (topic: an Arctic party surviving a winter with improvised shelter).
2. **Poon Lim: 133 days alone on a raft in the Atlantic, 1942.** Copies The Long Wait, 79x (the same topic is proven; tell it from his own account).
3. **Adrift with only a life jacket: a modern open-sea survival case built from the official inquiry report.** Copies Documentary Vault's adrift story, 246x (excluded from the cleaned count as a possible TV re-cut, but the topic is proven).

---

## 5. Declassified Cold War projects & spy stories (cold-war): MAYBE, low-medium confidence

**Why MAYBE in one line:** there are breakouts, but the biggest are 1-3-hour distributor compilations and re-uploaded TV, and vidIQ shows spy and secret searches falling about 48%.

**Queries [M-yt]:** "cold war secret projects" (25/22/6, **0.27**), "declassified cold war documentary" (25/25/16, 0.64), "cold war spy story" (25/25/21, 0.84), "abandoned cold war base" (25/25/5, **0.20**).

**Evidence**
- 94 unique long; 46 at 3x+. **13 removed** (Get.factual / Get.history distributor compilations, Banijay History, History Channel re-uploads, "Nuclear warfare Documentary Films"). Cleaned: 36/81 = 0.44; 14 small-channel videos from 13 channels [M-yt].
- The "projects" and "bases" queries, which are the Scout's core angle, have the **lowest outlier rates measured anywhere (0.27 and 0.20)**. Spy stories carry the niche [M-yt].
- vidIQ [M-vq]: "cold war documentary" volume 78, competition 53, 10.8K US a month. **"cold war secrets" −49%, "cold war spies" −47.7%, "history of the cold war" −30.9%.** Demand is shrinking.
- Big channels (BE AMAZED, National Geographic, Exploring the Unbeaten Path) take 71% of views [M-yt].

**Top outliers** [M-yt; dates M-ta]
| Video | Channel (median) | Views | Outlier | Published |
|---|---|---|---|---|
| [The British Agent Inside the KGB: The Spy Story of the Century](https://www.youtube.com/watch?v=c1pNH3UuRIg) | Librarian (2.4K) | 318K | 133x | 2025-05-12 |
| [CIA Secret Wars: The Age of Undercover Operations](https://www.youtube.com/watch?v=d7nOnLtqtrI) | Pure Declassified (7.7K) | 1.50M | 195x | 2026-07-06 |
| [Camp Century: The U.S. Army's Top Secret Arctic City in Greenland](https://www.youtube.com/watch?v=E67X58oa1vs) | Get.history (13K; distributor) | 1.13M | 87x | 2025-10-31 |
| [The Smallest Clue That Triggered a Massive Spy Hunt in America](https://www.youtube.com/watch?v=xxdVGzcft44) | Cold War Chronicles (2K) | 126K | 63x | not checked |
| [Every Cold War Secret Project Explained in 12 Minutes](https://www.youtube.com/watch?v=vLiG8OqBSQk) | Doodler Explains (4.7K) | 110K | 24x | not checked |

**Red team:** Watch time in this niche is won by 2-3-hour "extra long documentary" compilations of licensed TV made by distributors. A 12-minute original narration cannot match their session time, and the searches for our angle (secret projects, bases) are both falling (about −48%) and the weakest for outliers in our sample (0.20-0.27). Public-domain NARA footage is plentiful, but that is also why everyone uses the same clips, which makes "unique value" harder to show.

**3 first-video ideas**
1. **Oleg Gordievsky: the KGB colonel who spied for Britain, and his 1985 escape.** Copies Librarian, 133x (UK angle, US/UK appeal).
2. **Camp Century: the US Army's nuclear-powered city under the Greenland ice** (Project Iceworm). Copies Get.history, 87x (proven topic; we do the 20-minute, sourced version).
3. **The tiny clue that broke a Cold War spy case** (e.g. the Hollow Nickel case and Rudolf Abel). Copies Cold War Chronicles, 63x.

---

## 6. Forgotten industrial & engineering disasters (industrial-disasters): MAYBE, medium confidence

**Why MAYBE in one line:** the fewest real small-channel breakouts (9 channels), 81% of views going to established leaders, and a small seed keyword.

**Queries [M-yt]:** "industrial disaster documentary" (25/24/12, 0.50), "engineering disasters explained" (25/22/10, 0.45), "boston molasses flood" (25/14/5, 0.36), "worst industrial accidents in history" (24/21/13, 0.62).

**Evidence**
- 72 unique long; 34 at 3x+. 8 removed (Wonder/Code Red, Seconds From Disaster and Modern Marvels re-uploads, Banijay Science, GBH News). Cleaned: 27/64 = 0.42; 10 small-channel videos from 9 channels [M-yt].
- Big channels: Practical Engineering (1.3M median; Taum Sauk 11.5M), Tasting History, Dark Records take 81% of views [M-yt]. The Scout's own example (Boston Molasses Flood) already has 14 long videos in a single search, including Practical-scale channels.
- vidIQ [M-vq]: "industrial disaster" volume 66, competition 51, about 27K a month worldwide, no US figure. "seconds from disaster" volume 69, competition 32, US the top market at 23%: the demand is for the TV-style format.

**Top outliers** [M-yt; dates M-ta]
| Video | Channel (median) | Views | Outlier | Published |
|---|---|---|---|---|
| [Bhopal: The Worst Industrial Accident in History](https://www.youtube.com/watch?v=v-DnFRlqq30) | Geographics (7.8K) | 829K | 106x | 2023-03-29 |
| [The Price of Negligence: Inside History's Deadliest Industrial Disasters](https://www.youtube.com/watch?v=MIGo4sQUBoM) | Wild Weather (732) | 81K | 111x | 2025-12-22 |
| [The Night Shift at the Blast Furnace: 239 Workers Killed by Molten Steel](https://www.youtube.com/watch?v=k5S6USSWK9c) | Marcus Alaric (28) | 2.5K | 91x | 2026-03-07 |
| [The Tragic Story of Boston's Deadly Molasses Disaster](https://www.youtube.com/watch?v=-bK0e6Bxk30) | Forgotten Disasters (1.9K) | 44K | 23x | not checked |
| [40 Minutes Of Horrifying Workplace Incidents](https://www.youtube.com/watch?v=rcTzTultlh0) | The Aftermath Archive (742) | 75K | 101x | 2025-07-17 |

(Marcus Alaric's 91x is 2.5K views: an example of how the ratio flatters tiny medians.)

**Red team:** The two incumbents (Plainly Difficult and Fascinating Horror, each over 1M subs) plus Practical Engineering have already made the definitive version of every famous case, and they upload often. Our only open lane is obscure disasters, which have weak search demand (about 27K a month for the seed). Some of the outliers that do break through ("Horrifying Workplace Incidents") sit right at the edge of YouTube's distressing-content line. A careful, analytical tone is safer and less clickable.

**3 first-video ideas**
1. **Bhopal 1984: the chain of switched-off safety systems behind the gas leak.** Copies Geographics, 106x (a deep single case, not a compilation).
2. **Negligence ignored: three disasters where the warnings were on paper first** (sourced from the official inquiries). Copies Wild Weather, 111x, Dec 2025.
3. **A night shift at a blast furnace: a forgotten steelworks catastrophe told from the workers' side.** Copies the Marcus Alaric topic (a weak absolute view count, so this is a test idea only).

---

## 7. Stickman psychology of everyday behaviour (stickman-psych): NO, medium-high confidence

**Why NO in one line:** the best raw numbers in the set, but they come from an AI clone farm whose searchers are mostly not in the US or UK, and the format sits on two July 2026 policy lines.

**Queries [M-yt]:** "psychology of people who" (23/17/13, 0.76), "psychology of people who are always late" (24/9/5, 0.56), "why some people psychology explained" (22/18/18, **1.00**), "signs of high intelligence psychology" (24/13/11, 0.85).

**Evidence**
- 54 unique long; 44 at 3x+ (0.81). 39 small-channel 3x+ videos from 26 channels; only 4 big channels, 15% of views [M-yt]. Note that only 54 long results came back from about 93 results: **many results are under 8 min** (Shorts and short videos).
- Breakouts at 200-3,000x on channels with medians of 300-15,000: MindToAct 3,065x, Thynksee 2,695x, Slightly Smarter 1,715x, Hidden Psychology Code 801x, Unf*ck Everything 700x, Mr Psychology Talks 605x, Psychology Simplified 521x, Apex Psychology 300x, Deep Primate 281x, PsychToons 252x [M-yt]. 4 of the top 7 were published in the last 12 months [M-ta].
- vidIQ [M-vq]: "psychology of people who" volume 96, competition 52, 173K US a month, but **top markets PK 21%, IN 17%, US only 7%**. Most of the audience is in low-RPM markets, against our US/UK mission.

**Top outliers** [M-yt; dates M-ta]
| Video | Channel (median) | Views | Outlier | Published |
|---|---|---|---|---|
| [Psychology of Intelligence: Why Some People Learn Instantly](https://www.youtube.com/watch?v=v6pAgrugyPc) | MindToAct (365) | 1.12M | 3,065x | 2026-09-09 |
| [The Psychology of People Who Hate Being Told What to Do](https://www.youtube.com/watch?v=i8W-oklT5j0) | Hidden Psychology Code (366) | 293K | 801x | 2026-10-24 |
| [The Psychology of People Who Are Lazy but Ambitious](https://www.youtube.com/watch?v=UCP_be8pT50) | Unf*ck Everything (4.3K) | 3.01M | 700x | 2025-11-15 |
| [Psychology of People Who Don't Use Social Media](https://www.youtube.com/watch?v=Mcq7fSExS2c) | Mr Psychology Talks (4.4K) | 2.66M | 605x | 2026-02-11 |
| [Psychology of People: Who Sleep With the TV On](https://www.youtube.com/watch?v=53osD35dS1A) | Psych Loop (3.4K) | 769K | 226x | not checked |

**Red team:** The data shows a lottery, not a business. Dozens of near-identical AI stickman channels publish the same "Psychology of people who..." template, which is the textbook case of the "mass-produced, repetitive" content that YouTube's July 2026 clarification makes ineligible for monetisation. The topic sits next to mental health, where an AI narrator giving behavioural explanations falls under the "AI experts on health topics" clause. The medians of 300-15K show that even the winners cannot repeat their hits, and vidIQ says only 7% of searchers are in the US. For a channel whose goal is a sustainable, monetised US/UK documentary brand, this is the wrong bet.

**3 first-video ideas** (for the record only, not recommended)
1. The psychology of people who resist being told what to do (reactance), research-led. Copies Hidden Psychology Code, 801x, Oct 2026.
2. Why some people quit social media, and what the studies show. Copies Mr Psychology Talks, 605x.
3. Why some people need the TV on to sleep. Copies Psych Loop, 226x.

---

## Final recommendation for the CEO (ranked)

1. **Forgotten everyday America 1950s-80s: GO.** The best combination of small-channel breakouts (26 channels), low crowding (12% big-channel share), the lowest vidIQ competition (28) and growing search (+49.5%). The condition is that we must **not** make "100 things" slideshows. We make single-subject archival documentaries with real sources, which also answers the policy red team.
2. **Dead car brands: GO.** 19 small channels broke out, with fresh hits (Dec 2025 to Sep 2026) and the best RPM band. The condition is a solved image-licensing plan before video 1 (Wikimedia/CC, manufacturer heritage press kits with stated terms, or illustration), and a long-tail topic list that avoids the brands Donut has already covered.
3. **Rise-and-fall of US/UK brands: GO, medium confidence.** It has the freshest hits but the most crowding (87% big-channel share, competition 72). It is best as a sub-strand, not a standalone channel.

**Analyst's note for the critic and the CEO:** the top 3 overlap heavily. The same channels (When America Made Everything, Dear Old Blighty) appear in more than one of them, and one viewer (US/UK, 45+, nostalgia for vanished things) watches all three. One combined positioning, **"what happened to the America (and Britain) we grew up with": stores, brands, cars, everyday life**, would give a 100+ topic runway and carry the strongest data from all three. It would still stay narrow enough for the algorithm to learn the audience. This is a recommendation, not a measured result.

**Not recommended now:** survival (MAYBE: the lane is TV re-uploads; reconsider as "animated survival stories", where competition is 22), industrial disasters (MAYBE: incumbents own it), Cold War (MAYBE: falling demand), stickman psychology (NO: policy and audience geography).

## What could not be checked

- **YouTube Data API:** 403 PERMISSION_DENIED, so it was not used.
- **Search rank position:** the tool sorts by outlier, so I could not say who holds positions 1-5 for each query.
- **Recency** was checked only for the top 7 small-channel outliers per niche (49 videos). Videos marked "not checked" had no date fetched. The TubeAlfred credits ran out after that batch (49 credits used; balance 0).
- **US/UK share of viewers** for any competitor video is not visible. vidIQ topMarkets covers searches, not viewers, and shows only the top 3 countries.
- **The cleaning cuts** (which channels count as re-uploads or noise) are my judgment.
- **Monetisation status** of the breakout channels, and whether any were demonetised under the July 2026 rules, could not be verified.

## Budget used
- vidIQ: 7 keyword_research calls × 5 = **35 credits** (balance 110 → 75 measured; floor of 70 respected). No generation or publishing tools were used.
- TubeAlfred: 49 credits (video publish dates); the balance is now 0.
- yt_outliers.py: 28 searches (free).
