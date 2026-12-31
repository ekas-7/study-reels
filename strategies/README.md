# Strategies: what goes viral, and what we copy

Works for every subject (finance, tech, DSA), so it sits outside those folders. Checked on 31 December 2026.

| File | What it's for |
| --- | --- |
| [playbook.md](playbook.md) | The rules to follow when making a reel |
| [motion.md](motion.md) | How the viral reels are animated, with timings, and our version |
| [lessons.md](lessons.md) | Why real people's videos take off, ten lessons and a check before posting |
| [real-creators.csv](real-creators.csv) | The 76 Shorts by 19 creators behind those lessons |
| **[growth-plan.md](growth-plan.md)** | **Start here.** What to post in January, how we learn from it, and when to stop |
| [log-template.csv](log-template.csv) | Copy to `output/analytics/log.csv`, add your numbers, then run `./reels rank` |
| [research/](research) | The seven reports behind the plan: algorithm, frequency, retention, marketing, similar accounts, finance and tech topics |
| [arena/](arena/results.md) | How three plans competed, and what that changed |
| [trends.md](trends.md) | What's going viral in tech now, and the next reels to make |
| [results.md](results.md) | Our own channel's numbers, and when to continue or stop |
| [images.md](images.md) | The richer character pictures we need, with prompts |
| [experiments.md](experiments.md) | What to test next, and how to tell if it worked |
| [viral-reels.csv](viral-reels.csv) | 24 anime-hosted reels with views, shares, length, pacing and strategy |
| [case-jayantcreates.md](case-jayantcreates.md) | One account studied closely: a 518,000-view reel and what its other winners share |
| [video-tools.md](video-tools.md) | Outside video skills and shot libraries we could borrow from, and what to watch out for |
| `measure_pace.py` | Measures how often the picture changes in any reel file |

## The answer in one line

**People send these reels to friends.** The biggest ones teach one thing everybody knows, with a character people already like.

## The numbers

Middle value of each group, from `viral-reels.csv`.

| | 300k+ views (11 reels) | 80k–300k (9) | Under 80k (4) |
| --- | --- | --- | --- |
| **Shares per 100 views** | **9.7** | 5.1 | 2.2 |
| Likes per 100 views | 10.0 | 6.8 | 6.2 |
| Length | 63 s | 75 s | 85 s |

Shares separate the groups most. Marketing guides also say Instagram's Adam Mosseri named watch time, likes per reach and
sends per reach as the top signals in January 2025 ([Sprout Social](https://sproutsocial.com/insights/Instagram-algorithm/),
[Later](https://later.com/blog/instagram-reels-algorithm/)). We have not seen the original statement.

## The accounts

| Account | Character | Reels | Followers | Middle reel | Best reel |
| --- | --- | --- | --- | --- | --- |
| itsukiteachesmath | Famous (Quintessential Quintuplets) | 46 | 105k | 186k | 913k |
| zerotwotrades | Famous (Darling in the Franxx) | 20 | 19.5k | 83k | 317k |
| **askreika** | **Original** | 21 | 18.5k | 43k | 450k |
| waguri.trades | Drawn anime girl | 11 | 6.5k | 20k | 171k |
| midori.explains.finance (us) | Mixed | 21 | 6 | 24 | 218 |

A famous character gives a faster start. `askreika` shows an original one can also work, and nobody else owns her.

## Us against them

Scores out of 10 are Claude's judgement. The other numbers are measured.

| | Viral reels | Ours | Fix first? |
| --- | --- | --- | --- |
| Topic everyone knows | 9 | 3 | **Yes** |
| Reason to send it to a friend | 9 | 3 | **Yes** |
| Different pictures of the character | 8 | 3 | **Yes** |
| Strong character personality | 8 | 4 | Yes |
| Clear opening line | 7 | 7 | No, ours are good |
| Picture changes per 10 s | 3.3–17 (middle 5.7) | 2.3–4.0 (middle 3.0) | Yes |
| Longest still picture | 1–9 s (middle 3.6) | 4–10 s (middle 7.3) | Yes |
| Length | 27–108 s | 29–45 s in the 14 measured | No, test longer later |

## Fast cutting is not the secret

`itsukiteachesmath`'s 714k reel changes only 3.3 times per 10 s, close to ours. Its weakest reel (24k) changes 16.8 times.
Speed can't rescue a hard topic or a slow start.

## What we can't be sure of

- 24 reels from four accounts that were already doing well. We never see the copies that failed.
- Shares and views feed each other, so shares may be partly a result of going viral.
- The two trading accounts and `itsukiteachesmath` get fewer views on recent reels than on early ones. Newer reels have had less time, but the format may also be wearing out.
- Nobody listened to the audio, so voice and music are not compared.
- `askreika`'s 450k reel could not be opened for measuring. Only its views are known.
