---
name: pdf-to-reels
description: Turn a PDF of notes into anime-host vertical reels with every point covered. Use when a PDF is dropped in input/, or for "make reels from this PDF", "waifu reels", "shorts from my notes".
---

# PDF to reels

Work through the steps in order. Do not skip the reading or the review: the checker finds missing points, not wrong ones.

## 1. Extract
`./reels extract "input/<file>.pdf"`, then read `work/<name>/units.md` in full. Every line is a unit with an id.
For a trial of a long PDF, add a page range: `./reels extract "input/<file>.pdf" 10-11` makes `work/<file>-p10-11/`. Report its coverage
as those pages only, never as the whole PDF.
To make a long PDF in batches, keep one project: write some reels, `./reels build <name> <ids>`, then `./reels render-one <name> <id>` for each.
`make` and `verify` keep failing until every unit is covered. Tell the person how much is done, and that it is not finished.

## 2. Read what the text layer cannot give
Look at every `pages/pNN.png` once, to catch diagrams, handwriting and layout that changes the meaning.
For each unit marked READ BY EYE, open its image and write what it says to `work/<name>/visual.json`, one fact per string
(for a formula: write it out with its powers, fractions and result):

    {"p2-f1": ["Client sends ClientHello to the server", "Server replies with its certificate"], "p4-s1": ["..."]}

Transcribe exactly what is there. Something illegible: ask the person, do not guess. Purely decorative: `[]`.
Words the extractor says it missed go under `"page-<n>"`.

## 3. Write `work/<name>/script.json`

    {"title": "...", "reels": [
      {"id": "01", "title": "...", "beats": [
        {"who": "partner", "say": "...", "mood": "happy", "card": {"type": "title", "text": "..."}, "covers": ["p1-u1"]}]}]}

**Reels.** One question each, fully answered, in 30 to 45 seconds and 70 to 115 spoken words. Use as many reels as the notes need; never drop a point
to save one. Most viewers meet a reel at
random, so each is complete: re-explain in one short line any idea it needs, and never mention another reel, a part number or "next".
The order of the series belongs in the post, not in the video.

**Two speakers.** The `lead` knows the topic and explains. The `partner` is a keen student: she overreacts, asks what the viewer is
wondering, and says the common mistake out loud so the lead can correct it. Open with the partner, let her cut in every 2 or 3 beats,
and end on a small joke or reaction when it fits. Her lines are 3 to 10 words. A wrong claim of hers must be corrected in the very next
beat, and never goes in `covers`. Use the lead alone (leave out `who`) only if the person asks for one host.
Hosts and voices come from `config.json`; set `host`, `partner` or `voices` in the script only when the person asks.

**Beats.** One or two short sentences, up to 28 words. The first is the hook: a question, a surprising fact or a mistake people make,
never "in this video". Last beat: the payoff, a takeaway or a joke
that answers the hook, so the reel loops well.

**Tone.** Warm, quick, a bit playful, like a clever friend before an exam. Explain, with a concrete example where the note
is abstract. No filler, no emoji. Never add a fact that is not in the notes unless it is common knowledge needed to explain one, and
never contradict them. If a note looks wrong, tell the person.

**Speaking.** Write what is to be read aloud. When the voice would stumble (formulas, code, odd acronyms), add `"say_as"` with a
phonetic spelling; captions still show `say`. Repeated words go in `say_as` in `config.json`.

**Moods.** `idle` (talks), `happy` (hook, payoff), `thinking` (question), `working` (steps), `worried` (mistake, risk),
`patted` (surprise), `sleepy` (joke). Vary them.

**Cards.** The card shows, the voice explains; do not print the sentence being spoken. Leave `card` out to keep the last one up.
`**word**` highlights.

| type | fields | limits |
| --- | --- | --- |
| title | text, sub? | text 7 words |
| points / steps | title?, items | 4 items, 7 words each |
| number | value, label | value 6 characters |
| define | term, text | text 14 words |
| formula | text, legend? | 3 legend lines |
| compare | left, right: {title, items} | 2 items a side |
| table | title?, head, rows | 3 columns, 4 rows; split longer tables |
| figure | src (`figures/p02-1.png`), caption? | only when readable on a phone; else rebuild it as steps |

**Charts.** A chart copied from a slide has hairlines and labels too small for a phone. Redraw it from the slide's own data as a 1500 x 640 PNG in
`work/<name>/charts/` (extract empties `figures/`): thick lines, 3 to 5 labels of 50 px or more, the reel's colours, background `#fffdf7`.
Check a few points against the slide. Use it as `"src": "charts/<file>.png"` with a caption of one line.

**Shots.** This is the house style for every subject: a reel is a chain of small shots, not one picture with changing text. Read
`strategies/motion.md`, `strategies/playbook.md` and `strategies/lessons.md` first. Fields and things: "The scenes style" in `docs/SCRIPT.md`. A whole reel written this way: `examples/lottery/script.json`.
- Set `"places"` for the subject: `["tech", "classroom"]` for computing, `["shop", "bedroom", "paper"]` for money, `["classroom", "paper"]` otherwise.
- Beats with a `card` get automatic shots. Write `shots` by hand for the hook, the main example and the last beat of every reel.
- Hook: `close`, `burst`, `move: push`, a `headline` of two short lines. It is also the cover.
- A new shot every 1.5 to 2 seconds, on a word. `cut` for most, `whip` or `zoom` only when the place or the speaker changes.
- The object acts out the sentence: a sum adds up, a coin shrinks, a stamp lands, a number rolls. If a subject needs a thing that doesn't
  exist yet, add it to `thing()` in `tools/scenes.py` and to the table in `docs/SCRIPT.md`.
- One `quiz` per reel where the notes allow it, with `hold` of about 1.3 so the viewer can answer, then a shot with `reveal`.
- Last shot: `duo`, with a `sticker` that says who to send it to.
- Colour one or two caption words a beat with `keys`.

**covers.** List the units a beat really teaches. All of a unit's numbers and acronyms and most of its key words must be in that beat's
speech, card or shots. Split a dense unit over several beats that each claim it. Headings count: name the topic.

## 4. Check
`./reels cover <name>` until it reports 100%. Fix the script, never the checker.
Then compare the script with the page images yourself, page by page: is each point explained correctly, in the right order, with
nothing twisted by the shortening? Fix what you find.

## 5. Build and look
`./reels build <name>`, then `./reels look <name> 01` for each reel, and read the PNGs. Look for cards too full, captions over a face, text cut off, wrong mood,
reveals out of step. A reel over 50 seconds: split it.

## 6. Render and verify
`./reels make <name>` (or with ids for only some reels), then `./reels verify <name>`, which listens to the finished files.
Give the person the reels in `output/<name>/`, the coverage line exactly as printed, and anything you were unsure of.
