# Characters

Each reel has a `host` (the lead) and, when the script gives her lines, a `partner`. Defaults are in `config.json`; `"host"` and
`"partner"` in `script.json`, or inside one reel, override them.

| Host | Look | Source |
| --- | --- | --- |
| `midori` (default lead) | Green hair, red bows, round glasses, navy cardigan | Made for this repo with an image generator |
| `hana` (default partner) | Pink hair, elf ears, flower halo, sailor top | Made for this repo with an image generator |
| `momo` | Pale pink hair, ram horns, floppy ears, bell collar | Supplied sheet. Origin not confirmed |
| `jeanne` | Silver hair, gold eyes, navy coat with a fur collar | Supplied sheet. Fan art: looks like Jeanne d'Arc (Alter) from *Fate/Grand Order* |
| `yor`, `shinobu`, `hinata`, `maki`, `mitsuri`, `annie` | | Fan art: see "Before you publish" in the [README](../README.md) |

All lip-sync except `annie`, whose sheet has no open mouth. The sheets for `midori` and `jeanne` had none either, so theirs are
drawn on by the tool below.
All four are cut from 1078 px sheets enlarged with `tools/enlarge_sheet.py`, so they stay sharp at full size.

## Make your own

An original character avoids the fan-art problem and becomes part of your own brand. Check your image generator's terms on commercial use.
Paste this into an image generator, changing CHARACTER,
OUTFIT and the palette.

```text
Draw one sprite sheet of a single original anime character, for an animated host of short study videos.

CHARACTER: Sumi, an original character, not based on any existing anime, game or real person. A woman in her mid-20s, clearly adult, a clever and playful tutor. Shoulder-length ink-black hair with a soft navy sheen, blunt fringe, and a small bun on the viewer's right side held by a red pencil. Large warm amber-brown eyes, thin round dark glasses, friendly face.
OUTFIT: deep navy cardigan over a cream high-collared blouse, a small vermilion red ribbon tie, and a tiny gold fountain-pen pin on the viewer's left side of the cardigan. Modest and neat.
STYLE: clean modern anime cel shading, bold dark ink outlines, flat colours, simple shadows, little fine detail. Palette: navy, cream, vermilion red, small touches of gold. She must stand out against an amber circle and a cream background.

SHEET LAYOUT
- One tall PNG, 1152 x 4032 px: 2 columns and 7 rows. Each cell is 576 x 576 px.
- Left column is frame A, right column is frame B.
- Fully transparent background. If that is not possible, plain pure white.
- No grid lines, labels, numbers, text, borders, shadows or watermark.
- At least 40 px of empty space between rows and between columns. Nothing crosses into another cell.

IN EVERY CELL
- Head and upper body, facing forward, cut off in a straight horizontal line at the waist.
- Same character, outfit and accessories. Same head size, in the same place in the cell.
- Never mirror her. The bun, pencil and pin stay on the same side.
- The whole mouth is visible: no hair or hand over it, except the chin touch in row 2.
- Frame B is frame A with only the named change. Everything else stays identical.

POSES, TOP ROW TO BOTTOM
1. Idle.      A: calm small smile, mouth CLOSED, eyes open, arms down.   B: the same, eyes closed (a blink).
2. Thinking.  A: hand on chin, looking up to the left.                   B: the same, looking up to the right.
3. Working.   A: typing on a desk edge, left hand raised.                B: the same, right hand raised.
4. Happy.     A: EXACTLY the pose of row 1 frame A, same head, eyes and shoulders, but the mouth is OPEN as if talking, with a light blush.   B: the same, eyes closed in a smile.
5. Worried.   A: frowning, one sweat drop by the forehead.               B: the same, sweat drop lower on the cheek.
6. Sleepy.    A: eyes closed, head tilted, small "z".                    B: head slightly lower, bigger "Z".
7. Head pat.  A: surprised and blushing.                                 B: eyes squeezed shut, blushing, one small heart.

The "z" and the heart float close to the head, inside the same cell.
```

Row 1 A and row 4 A must match except for the mouth and blush: lip-sync swaps only the mouth between them.

## Add her

Ask Claude Code: "add this sheet as a host called sumi". By hand:

1. Cut the sheet, which needs a transparent background and should be at least 1000 px wide:

       .venv/bin/python tools/add_host.py sheet.png sumi/cardigan

   A sheet under about 2000 px wide looks soft on a phone. Enlarge it first (`./setup.sh --upscaler`, once):

       .venv/bin/python tools/enlarge_sheet.py sheet.png work/big.png

   It replaces `host/characters/sumi/cardigan/`. With several outfits, the first by name is used.
2. Open `work/.host/sumi-faces.png`, calm face left and happy face right, and find the mouth. The corner of each face is 130,150 and
   every 2 pixels are 1 unit. If the happy mouth is closed, run step 1 again with `--draw-mouth X,Y` to paint an open one there.
3. Add her to `hosts` in `config.json`:

       "sumi": {"accent": "#C8322B", "accent2": "#E9A23B", "paper": "#F7EBD6", "ink": "#1D2420", "mouth": [240, 271, 33, 20, 0, 2]}

   | Field | Meaning |
   | --- | --- |
   | `accent` | Highlights, card shadow, her caption colour. White text must be readable on it |
   | `accent2` | The circle behind her. Pick something her clothes stand out from |
   | `paper`, `ink` | Background and text |
   | `mouth` | Mouth centre x, y, half its width, half its height, then the happy frame offset printed by step 1. All in units of a 480 x 548 frame. `null` turns lip-sync off |

4. Set her as `"host"`, then `./reels build <name>` and `./reels look <name> 01`. If you see an edge around the mouth, adjust `mouth`.
