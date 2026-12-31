# Motion: how the viral reels are animated

Studied frame by frame on 31 December 2026: the first 15 to 24 seconds of five reels, and about 25 frames a second around some of their cuts.
This is now our standard workflow for every subject: the `scenes` style in [docs/SCRIPT.md](../docs/SCRIPT.md#the-scenes-style).

## The main difference

Our `cards` reels were **one picture with changing text**: same host, same spot, a card on top. Theirs is **a chain of small shots**.
Every few words something new happens: a new pose, a new place, a closer camera, or an object that moves.

## How each account does it

| | itsukiteachesmath | zerotwotrades | askreika |
| --- | --- | --- | --- |
| Looks like | Sticker collage | Slides with a chart | 3D film |
| Host | New drawing on almost every phrase (fractions reel) | New drawing on most slides | One 3D model that moves |
| Between shots | Hard cut, a quick blur when the place changes | Whole slide blurs in | Hard cut: wide, close, object |
| Inside a shot | Slow zoom on the question, then snap back | Chart draws itself, then holds still | Camera circles and moves closer |
| Captions | 1 to 3 words beside her | A phrase per slide | **One word**, middle of screen, key word yellow |
| Place | Classroom, then notebook paper | Plain pale pink | Bakery street, then a table |

## Transitions, with timings

| Move | Seen | Length | Use it for | Ours |
| --- | --- | --- | --- | --- |
| **Hard cut on the word** | itsuki, askreika | 1 frame | Most changes | `cut` |
| **Blur-in** | zerotwo at 1.0 s and 2.2 s | 0.1 s | New slide, same mood | `blur` |
| **Blur, then new place** | itsuki at 5.96 s | 1–2 frames | Classroom to notebook | `whip`, `zoom` |
| **Motion-blurred slide-in** | itsuki at 6.0 s | about 0.2 s | A title word flying in | `whip` |
| **Slow zoom, snap back** | itsuki at 15.1–16.2 s | 1.1 s | "What is a third of twelve?" | `"move": "push"` |
| **Wide to close-up** | askreika at 3 s and 8.5 s | 1 frame | A punchline or secret | `mid` then `close` |

**Nobody uses fancy transitions.** No spins, page turns or star wipes in anything we looked at. They are short, and they land on a word.

## Things that move

- **The object acts out the sentence.** "Sold it in 10 pieces": we see the loaf cut in 10. "For $3,000": a slice drops on a plate, then a price tag pops up.
- **The chart draws itself** as she talks, and never appears finished.
- **The quiz hides the question** behind a blurred card and a "?" for half a second, then shows it.

## Why it feels interactive

1. She asks **you** something, and there is time to answer.
2. She looks at you in close-up.
3. A second voice says what you were thinking.
4. Something changes before you get bored.

## Our rules now

| Rule | Number |
| --- | --- |
| New shot | every 1.5–2 s, on a word |
| Transition length | 0.1–0.25 s |
| Hard cuts | about half of all changes |
| Whip or zoom | only when the place or speaker changes |
| Captions | 1–3 words, key word yellow |
| Different framings | at least 4: close, waist-up, small beside an object, both hosts |
| Places | 3 or 4 |
| Quiz | 1 per reel, with a timer |
| Last shot | a reason to send it to someone |

## What we still can't copy

- **New drawings on every phrase.** We have 7 moods in one outfit, so we change the framing instead. The packs in [images.md](images.md) fix this.
- **A camera moving around her.** That needs a 3D model.
- **Their sound.** Nobody listened to it. Our whooshes, ticks and pops are our own choice.
