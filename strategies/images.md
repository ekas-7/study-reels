# Richer pictures

**The gap:** viral reels show her full-body, close-up, as a tiny chibi, holding things, in a real place. Ours show the same
waist-up framing in the same spot with 7 moods.

## What each reel needs

| Picture | Used for | Seen in |
| --- | --- | --- |
| Big close-up, strong emotion | First second | askreika, 320k |
| Full body, leaning towards you | Hello, or the promise | Pythagoras, 913k |
| Glasses on, holding a book | "Let me explain" | Pythagoras, 913k |
| Chibi, small in a corner | Next to a chart | zerotwotrades, 317k and 102k |
| Pointing up or sideways | At the formula | zerotwotrades, 102k |
| Finger on lips, or peeking in | Secret, joke | Fractions, 496k |
| A place: classroom, bakery, bedroom at night | Makes it a story | askreika, 408k |
| Props: coins, calculator, exam paper, stickers | Fill empty space | Photosynthesis, 557k |

## Pack 1: poses (make one for Midori, one for Hana)

Give the image generator her existing picture as a reference, then paste:

```text
Same character as the reference image: same face, hair, accessories, outfit and colours. An original character, clearly adult, mid-20s. Modest, neat outfit.
Clean modern anime cel shading, bold dark outlines, flat colours.

One sheet, 3 columns and 3 rows, fully transparent background (or plain white). Large gaps between drawings. No text, labels, borders or watermark.
1. Full body, leaning forward, hands behind her back, big smile.
2. Full body, holding a book against her chest, adjusting her glasses.
3. Waist up, pointing up with one finger, confident, mouth open.
4. Waist up, pointing to the viewer's left at empty space.
5. Face close-up, shocked, wide eyes, hands on cheeks.
6. Face close-up, smug half-smile, one eyebrow raised.
7. Waist up, finger on lips, winking.
8. Waist up, holding a fan of banknotes, sparkling eyes.
9. Waist up, head on a desk, exhausted, papers around her.
```

## Pack 2: chibi

```text
Same character as the reference image, drawn as a chibi: big head, tiny body, simple shapes, bold outline, sticker style.
One sheet, 3 columns and 2 rows, transparent background, large gaps, no text.
1. Standing, arms out. 2. Jumping with joy. 3. Crying a puddle. 4. Holding a giant coin. 5. Asleep on a book. 6. Peeking over an edge, only eyes and hands visible.
```

## Pack 3: places (no people)

```text
Anime background painting, vertical 9:16, no people, no text, no logos. Soft light, slightly blurred, calm empty area in the middle for text.
Scene: [an empty sunny classroom] / [a cosy bakery with a blank price board] / [a student's bedroom at midnight, desk lamp on] / [a night city street seen from a cafe window].
```

## Before using them

- Transparent PNG, at least 1500 px on the long side.
- Hands, glasses and hair bows match her normal picture.
- Drop the files in `host/characters/<name>/poses/`. The template can't show them yet. That needs a small change to `template/` and `tools/build.py`.
