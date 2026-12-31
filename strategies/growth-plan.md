# Growth plan, January 2027

**In one line:** make reels about things people already own or owe, find the three that strangers like most, then retell those with a new setting.

- **Tech leads.** Three reels got 122–152 views each. Finance's middle reel got about 27 [our data]. We don't know if the topic, the look or posting 21 at once caused the gap.
- **Finance stays on the same account** and gets ten everyday-money reels to prove itself.
- **YouTube is a free second copy.** Our Shorts there have 1–6 views; the channel's 203 subscribers date from its anime edits [our data], which may be why.

**The 30 old lecture reels (1–5 January): I recommend the owner stops them before 06:06 on 1 January, or stops the rest as soon as possible.** They repeat the style behind that 27, and Meta's spam rule names very high posting frequency [official]. No penalty is proven. If they go out, see the end.

## When we post

| Channel | Days | Time (IST) |
| --- | --- | --- |
| Hana, tech | Monday to Saturday | 19:30 |
| Midori, finance | Mon, Wed, Fri, Sat | 20:30 |
| YouTube | The tech reels only | After Instagram |

3–9 posts a week go with 12–18% more reach per post than 1–2 [study: a link, not proof]. Studies disagree on the best hour, so we fix one and stop thinking about it.
**Never post an unchecked reel.** If a tech reel fails its check or is late, post a checked spare in its slot; it counts. No spare ready: skip the slot. If both channels are late, skip finance first and move that reel to its next free slot.

## 1–14 January: explore

✓ = made, but the owner still has to watch it. New reels run 25–40 s. Files and captions: `output/january/`.

| Jan | Tech | Finance |
| --- | --- | --- |
| Fri 1 | "Why is this USB port blue?!" ✓ | |
| Sat 2 | "There's no yellow on my screen?!" ✓ | "₹1 today. ₹2 tomorrow. Guess the total." ✓ |
| Mon 4 | "Why does my phone hate gloves?!" ✓ | "I got a 5 percent raise! I'm rich!" ✓ |
| Tue 5 | "They deleted the message! What did it say?!" ✓ | |
| Wed 6 | "My charger is broken! Again!" ✓ | "How long until my money doubles?!" ✓ |
| Thu 7 | "My computer can't add 0.1 plus 0.2!" ✓ | |
| Fri 8 | "My parcel is here! He just needs me to dial a code." ✓ | "Zero percent interest! It's basically free!" ✓ |
| Sat 9 | "Full signal! And nothing loads!" ✓ | "In 20 years I'll have 1 crore!" ✓ |
| Mon 11 | "I set the limit to 80! Why is it at 100?!" ✓ | "A loan at only 10 percent!" ✓ |
| Tue 12 | "One wrong letter. Tap. Tap. Missed again!" ✓ | |
| Wed 13 | "I can see the wall through this TV!" ✓ | "Rates went up, but my EMI didn't change!" ✓ |
| Thu 14 | "My phone is locked. Nobody can read anything!" ✓ | |

- **15 and 16 January, tech:** follow-ups to a breakout, or two spares, both made (why your phone's battery dies first; how a phone knows which way is up). On these two days they don't count.
- **15, 16 and 18 January, finance:** three other looks on purpose: the squares timelapse, the receipt and the credit card chat (`output/new-formats/`) ✓. That makes ten. They replace the talking-host versions, so don't post both.
- **20, 22 and 23 January, finance:** "I earned ₹10,000 more. Now I owe ₹61,500 in tax?!", your salary texts you, and "It fell 50%. Then it rose 50%. I'm even!" ✓. The tax reel must go out before the Budget on 1 February, which can change the rule.

**No source, no post**

| Reel | Before it goes out |
| --- | --- |
| Deleted message | Say early: Android only, last 24 hours, history must already be on [official] |
| Parcel code | Built on [Jio's own warning](https://www.jio.com/help/helpful-tips/mobile/beware-of-call-forwarding-scams/), which describes fake delivery calls, not strangers borrowing a phone. It gives no cancel codes: Jio's differs from the others |
| Charger | Phone makers disagree on cleaning. Say lint can block charging; follow your maker's steps |
| Space bar, locked phone | Partly press sources. Try both on an iPhone and an Android first |
| Loans, raise, ₹1 crore | On screen: "₹50 lakh, 20 years, 7.75% to 8.5%, same EMI"; "10% flat, 3 years"; "6.17% inflation" (November; new figure on 12 January), assumed steady for 20 years. Recheck that day |

## Each reel

- **First 3 seconds:** the first word is about the object. Up to 6 words on screen, the same as the cover. Instagram predicts who leaves within 3 seconds, and who outwatches others on reels of the same length [official].
- **Ending:** the answer or joke, then cut.
- **Caption:** the words people would search, then "Send this to…" one kind of person, or an easy question, then assumptions and source. 3–5 hashtags; five is the limit [official].
- **AI label:** always on. Meta requires it for realistic AI audio [official]; that our voice counts is our reading.
- **Hosts:** Hana and Midori only. No tips, named securities or promised returns. MIT-based reels never earn money. Vary scenes and jokes: YouTube won't pay for template-like videos [official].

## The owner's 30 minutes a day

| Minutes | Job |
| --- | --- |
| 10 | Watch tomorrow's reels with sound and without; approve or reject |
| 5 | Try the trick on a real phone |
| 5 | Screenshot skip rate and watch time from the app |
| 10 | Answer every comment; leave two useful ones on similar small accounts |

Claude researches, makes, posts what's approved and logs the numbers.
**Once:** check Account Status; set the names to `Hana | Tech Explained` and `Midori | Personal Finance`.
**Not now:** paid boosts, engagement swaps, "comment for PDF".

## The loop

Put the numbers in `output/analytics/log.csv`, then run `./reels rank`. It ranks the reels and applies the rules below.

**Log each reel** at 24 hours, 72 hours and 7 days: views, skip rate, watch time, sends, saves, follows.
**During a round, change nothing except mistakes.**

1. **Rank.** Sunday 17 January, 20:00: rank the 12 tech reels by views at 72 hours. If two are within 20%, the lower skip rate wins. Shares are logged, but one or two are luck.
2. **Repeat.** 18–30 January, six pairs: a follow-up to a top-three reel (same situation, new setting, two each) against a fresh topic. Monday 18 is fresh; the first follow-up is Tuesday 19; then the order alternates.
   Fresh topics, chosen before the ranking. Made: three chats in a different look (your Wi-Fi router, Incognito mode and a free app text you, in `output/tech-chats/`) and a story, "I gave Hana my phone for one day". Made in the week they post, because the news can change: dearer phones, and glasses banned from sale.
   The chats differ in look as well as topic, so if they win, test a chat against a host reel on the same topic before crediting the topic.
3. **Decide.** Tuesday 2 February, after 19:30: if one side wins 5 or 6 of 6 pairs, it gets 3 of every 4 slots. Otherwise half and half. Luck alone gives such a win about 22% of the time, so it's a strong hint, not proof.
4. **Then one test at a time:** first the biggest leak (people leave in 3 s: opening; leave midway: length; watch but don't send: story format), then Hinglish.

**Breakout:** 400 views at 72 hours, about three times our first tech reels. It gets up to three follow-ups, on 15–16 January or on Sundays. They never count in a test.
**Hinglish:** the owner listens to four samples in `output/voice-samples/hinglish/` by 7 January. If one is good, it's the test after the leak: the same scripts in both languages.

## Continue or stop

Cutoffs are our own guesses. If slots were skipped, the dates wait: rank and judge only when all the reels in a group are old enough. If one reel of a pair is skipped, post that pair in the next two tech slots.

| Date | Channel | Continue if | Otherwise |
| --- | --- | --- | --- |
| 21 January | Tech | Middle of the 12 is 100+ views at 7 days | New format after round two |
| 21 January | YouTube | Middle Short has 10+ views at 7 days | Stop until March |
| 25 January | Finance | Middle of the ten is 100+ views, or 1 share per 100 views with at least 5 shares | Two a week in a story format for five weeks; pause if that fails too |

A platform warning or a wrong fact stops that channel at once.

## If the 30 old reels go out

- Tech on Instagram doesn't change.
- Finance starts on Friday 8 January, same order; a new rupee reel replaces the savings dare. Its verdict moves to 30 January.
- YouTube's test restarts with the 12 reels of 18–30 January. Its verdict moves to 6 February.

## Least sure of

1. That tech's lead is more than three lucky reels.
2. That a reel's rank at about 130 views predicts its follow-ups.
3. That stopping the 30 reels helps finance.
