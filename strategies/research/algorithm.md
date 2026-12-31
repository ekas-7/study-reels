**Bottom line:** Instagram tests each reel on a small group predicted to like it, then widens in stages. Our reels are getting that first test. Our data can't say why most stop there. The likeliest causes are weak early response, weak audience matching and 21 reels at once.

Pages were read through a text-extraction tool. "Summary only" means I saw only a search summary.

## 1. Path of a new reel

| Step | Status |
|---|---|
| Eligibility and originality checks | Documented [A, B] |
| Models read video, audio and text to classify topic | Documented in general [C, 2023]. LLMs process public Instagram posts daily; the stated gain is in search [D] |
| Shown to a small audience predicted to enjoy it, follower or not | Documented [A, E] |
| For each viewer: gather candidates, cut to about 100, predict actions, score | Documented [F] |
| Best performers go to a wider audience, then wider again | Documented [A, E]. Group sizes and pass marks are unpublished |
| Final list ranked as a sequence, not reel by reel | Documented, Q3 2026 [D] |
| A stalled reel can restart later | Inferred; no primary source found |
| Fixed 200/1,000/10,000-view tiers | Folklore |

Freshness is not our obstacle: nearly 45% of recommended Instagram Reels are under a day old, up more than 11 points from Q2 [D]. Meta's newer "generative retrieval", built to find posts before they gather engagement, was announced for **Facebook**, not Instagram [D].

## 2. Which actions matter

**Official order (no numeric weights are published):**
- **May 2023:** reshares, full watch, likes, audio-page visits, "roughly" in that order [G].
- **January 2025:** Mosseri: "watch time, likes and sends". Likes count slightly more for connected reach (followers), sends slightly more for unconnected reach (non-followers) [H]. This is the latest clear ordering I found.

| Action | Evidence |
|---|---|
| Watching under 3 s | Predicted by the Reels system [F] |
| Watch time against reels of the same length | Predicted: beating 95% of viewers of same-length reels [F] |
| Sends/reshares | Predicted [F]; stressed for non-followers [H] |
| Likes | Named top three [H] |
| Comments, following the author | Predicted [F]; weight unknown |
| Saves | Predicted in Explore [I]; not in the Reels predictions I extracted |
| Profile visits | Predicted for Feed recommendations [J]; weight unknown |
| "Interested" and survey answers | Predicted [F]; surveys also used [G] |

- Scores are weighted sums of predictions. Meta's papers show the formula but not production weights [K, L].
- On Facebook Reels, simple engagement rules matched users' stated interest with only 59.5% accuracy; a survey-trained model reached 71.5% [M, January 2026]. Watch time alone isn't the whole goal.
- "Skip rate" is an Insights metric for leaving in the first 3 s (summary only). I found no official statement giving its ranking weight.

**For us:** nearly all viewers are strangers, so aim for low early skips, then watch time for the length, then sends.

## 3. Cold start and account topic

- Meta described matching new content to audiences from "very few engagements" and giving new content exploration traffic [C, June 2023]. Current Instagram details are unpublished.
- I found no documented new-account bonus, penalty or warm-up period.
- Author data is a signal, including follower count and engagement [G]. A new account has little of it, so content signals and first viewers probably carry more weight (inferred).
- **Your Algorithm** lets viewers add or remove topics. It launched December 2025 and covered Feed, Reels and Explore by June 2026 [N].
- A November 2026 Meta paper says those interests feed retrieval and ranking. On average, 79.6% of newly declared interests got a matching video the same day [O]. So one obvious topic per reel should help (inferred). The paper doesn't show that a niche account gets a bonus.
- Search uses words in the username and profile name [P]. Put "finance" or "tech" there.

## 4. What explains our numbers

Views run 3-218 with a median of 27. That fits small first tests with few expansions, but doesn't prove it.

| Explanation | For | Against or unknown |
|---|---|---|
| Weak response | About 2 shares in 842 views | 95% range is roughly 0.03-0.86 per 100, too wide to judge one reel. No skip or watch data |
| 21 at once | Tech posted 3 and got 122-152 each. A Meta test ranker also lowered same-creator concentration [L] | That covers one viewer's list, not a daily account cap |
| Topic or audience match | The two finance hits had broad, shocking openings | Topic, title and opening changed together |
| Format | Tech may differ in look | The new-look finance reel was under an hour old |
| Age and luck | Reels were about a day old | Exact ages not recorded |
| Restriction | None shown | 97-100% non-followers argues against a full recommendation block. Check Account Status |

- Only 2 of 22 finance reels beat all three tech reels. If reels were independent, that is unlikely by chance (rank test, about p = 0.02). They aren't independent, so it shows a real gap but **not its cause**.
- We can't separate account, topic, batch size, format, posting time or age.
- 97-100% non-followers is expected with 0-10 followers. It isn't a sign of success.
- Don't use published benchmarks as targets. One vendor study found a median of 1,700 views, but for 1K-10K followers (3,141 reels, 356 accounts, not random) [Q].

## 5. Myths to drop

| Myth | Evidence |
|---|---|
| Secret shadowban | Instagram says it doesn't aim to limit content without explanation. Real eligibility limits exist and appear in Account Status [G] |
| Banned words such as "link in bio" | Mosseri denied it, 18 December 2026 [R] |
| Hashtags buy reach | Mosseri, March 2022: not a way "to get more distribution" [S]. They may help classification (summary only) |
| Exact view tiers | Stages are real; numbers are unpublished |
| Golden hour | No official rule found. Engagement speed is a listed Explore signal [G], so early response matters but no 60-minute cutoff is known |
| "Sends are worth 3-5 likes" | No published multiplier |
| "Originals get 40-60% more reach" | No official source found |
| You must buy ads | Instagram says it doesn't suppress content to sell ads [G] |

## 6. Five fair experiments

**Rules for all:** read every reel at exactly 72 hours. Randomise the order. Don't boost, delete or repost. Use different scripts, not near-duplicates. Decide the rule beforehand. Cutoffs are my statistical judgement, not Instagram's. Near misses mean "repeat".

1. **Batch size (do this first).**
   - Change: 8 single-reel days against 4 three-reel days, mixed at random.
   - Hold: account, format, length, topic mix, first posting time.
   - Reels: 20. Metric: views per reel.
   - Rule: post singly if the single-day median is at least double **and** 7 of 8 singles beat the batch median.

2. **Opening.**
   - Change: a concrete shock or money question against a plain topic statement.
   - Hold: topic type, length, host, time.
   - Reels: 16, in 8 matched pairs. Metric: skip rate, then views.
   - Rule: adopt the winner if it has lower skip in 7 of 8 pairs. With 100 views each, a gap under about 14 points between two reels is noise.

3. **Topic breadth.**
   - Change: everyday money against specialist finance.
   - Hold: opening style, format, length, time.
   - Reels: 16, in 8 pairs. Metric: views; also pooled sends.
   - Rule: 7 of 8 pairs wins. Otherwise keep both.

4. **Finance against tech.**
   - Change: channel and subject only.
   - Hold: one reel each per day, same template, length and opening type, with time slots swapped daily.
   - Reels: 16 over 8 days. Metric: views.
   - Rule: 7 of 8 days shows a real gap. It still can't separate subject from account.

5. **What predicts reach?** (no extra reels)
   - Change: nothing.
   - Record: views at 1, 6, 24 and 72 hours and 7 days; skip rate and average watch percentage at 24 hours.
   - Reels: 20 from the tests above. Metric: rank correlation of 24-hour skip and watch percentage with views gained **after** 24 hours.
   - Rule: 0.45 or stronger in the expected direction means work on that metric first. Weaker means unproven. Correlation isn't cause.

Trial reels suit tests, but third-party guides disagree on the follower minimum (200 or 1,000; summary only). Check whether the app shows the toggle.

## Sources

- A: creators.instagram.com/blog/recommendations-and-originality (30 Apr 2024)
- B: creators.instagram.com/blog/rewarding-original-creators-on-instagram/ (30 Apr 2026)
- C: ai.meta.com/blog/ai-unconnected-content-recommendations-facebook-instagram/ (29 Jun 2023)
- D: Q3 2026 earnings call, s21.q4cdn.com/399680738/files/content_files/META-Q3-2026-Earnings-Call-Transcript.pdf (Oct 2026)
- E: creators.instagram.com/blog/helping-creators-of-all-sizes-break-through (26 Feb 2025)
- F: transparency.meta.com/features/explaining-ranking/ig-reels-chaining/ (11 Nov 2025)
- G: about.instagram.com/blog/announcements/instagram-ranking-explained (31 May 2023)
- H: socialmediatoday.com/news/instagram-shares-algorithm-insights-for-2025/738034/ (22 Jan 2025; secondary, quotes Mosseri)
- I: transparency.meta.com/features/explaining-ranking/ig-explore/ (22 Jun 2026)
- J: transparency.meta.com/features/explaining-ranking/ig-feed-recommendations (14 Dec 2026)
- K: engineering.fb.com/2023/08/09/ml-applications/scaling-instagram-explore-recommendations-system/
- L: arxiv.org/abs/2609.18148 (Sep 2026; an experiment, 13,197 paired requests)
- M: engineering.fb.com/2026/01/14/ml-applications/adapting-the-facebook-reels-recsys-ai-model-based-on-user-feedback/
- N: about.instagram.com/blog/announcements/reels-algorithm-control (10 Dec 2025 to 10 Jun 2026)
- O: arxiv.org/abs/2611.19110 (Nov 2026)
- P: transparency.meta.com/features/explaining-ranking/ig-search/ (1 Dec 2026)
- Q: republicworld.com/initiatives/instagram-reels-get-nearly-12x-tiktok-s-views-for-small-creators-2026-12-15-143407 (Dec 2026)
- R: threads.com/@mosseri/post/DhGO47JgNMR
- S: blog.hootsuite.com/social-media-updates/instagram/hashtags-dont-affect-reach/ (22 Mar 2022; secondary)

No project files were edited.