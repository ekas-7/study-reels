"""Cuts a 2 x 7 sprite sheet (docs/CHARACTERS.md) into the 14 frames of a host.

usage: add_host.py sheet.png name/outfit [--draw-mouth X,Y]

The sheet needs a transparent background. Cells are cut on an even grid and all scaled alike, so the frames stay lined up
for lip-sync. Also writes work/.host/<name>-faces.png: idle and happy faces side by side, to read the mouth position from.

--draw-mouth is for a sheet whose "happy" pose has a closed mouth: it paints an open one there, centred on X,Y.
Positions are in the 480 x 548 units that "mouth" in config.json uses.
"""
import pathlib, re, shutil, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

MOODS = ["idle", "thinking", "working", "happy", "worried", "sleepy", "patted"]
W, H = 960, 1096  # Twice the units of "mouth", for sharper frames.
ROOT = pathlib.Path(__file__).resolve().parent.parent


def draw_mouth(frame, cx, cy):
    """Cover the closed mouth with the skin around it, then draw an open smile in flat cel colours."""
    cx, cy = cx * 2, cy * 2
    px = np.asarray(frame).astype(float)
    patch, (x0, x1, y0, y1) = px.copy(), (cx - 50, cx + 50, cy - 22, cy + 20)
    for y in range(y0, y1):  # Skin shading runs across the face, so blend between the two sides of each row.
        a, b = px[y, x0 - 6:x0, :3].mean(0), px[y, x1:x1 + 6, :3].mean(0)
        t = np.linspace(0, 1, x1 - x0)[:, None]
        patch[y, x0:x1, :3] = a * (1 - t) + b * t
    mask = Image.new("L", frame.size)
    ImageDraw.Draw(mask).ellipse((x0 + 6, y0 + 4, x1 - 6, y1 - 4), fill=255)
    m = np.asarray(mask.filter(ImageFilter.GaussianBlur(3)))[..., None] / 255
    frame = Image.fromarray((patch * m + px * (1 - m)).astype(np.uint8))
    k, half = 6, 33  # Drawn 6 times larger, then reduced, for smooth lines.
    big = Image.new("RGBA", (140 * k, 90 * k))
    d, at = ImageDraw.Draw(big), lambda x, y: ((70 + x) * k, (30 + y) * k)
    xs = np.linspace(-half, half, 60)
    upper = [at(x, -4 * (x / half) ** 2) for x in xs]
    lower = [at(x, -4 + 32 * (1 - (abs(x) / half) ** 2.3)) for x in xs[::-1]]
    d.polygon(upper + lower, fill=(178, 78, 82, 255))
    inside = Image.new("L", big.size)
    ImageDraw.Draw(inside).polygon(upper + lower, fill=255)
    tongue = Image.new("RGBA", big.size)
    ImageDraw.Draw(tongue).ellipse((*at(-21, 13), *at(21, 42)), fill=(232, 140, 138, 255))
    big.paste(tongue, (0, 0), Image.fromarray(np.minimum(np.asarray(inside), np.asarray(tongue)[..., 3])))
    d.line(lower, fill=(120, 58, 60, 255), width=2 * k + 2, joint="curve")
    d.line(upper, fill=(84, 40, 46, 255), width=3 * k, joint="curve")
    small = big.resize((140, 90), Image.LANCZOS)
    frame.alpha_composite(small, (cx - 70, cy - 38))
    return frame


def main():
    args = sys.argv[1:]
    mouth = None
    if "--draw-mouth" in args:
        i = args.index("--draw-mouth")
        mouth = tuple(map(int, args[i + 1].split(",")))
        del args[i:i + 2]
    if len(args) != 2 or not re.fullmatch(r"[a-z0-9-]+/[a-z0-9-]+", args[1]):
        sys.exit(__doc__)
    sheet, name = np.asarray(Image.open(args[0]).convert("RGBA")), args[1]
    who = name.split("/")[0]
    if (sheet[..., 3] < 10).mean() < .2:
        sys.exit("The background is not transparent. Export the sheet with transparency, or remove its background first.")
    h, w = sheet.shape[0] / 7, sheet.shape[1] / 2
    if not .9 < h / w < 1.1:
        sys.exit(f"Expected 2 columns and 7 rows of square cells, but this sheet is {sheet.shape[1]} x {sheet.shape[0]}.")
    cells = [sheet[round(r * h):round(r * h) + int(h), round(c * w):round(c * w) + int(w)].copy() for r in range(7) for c in range(2)]
    for c in cells:
        c[:int(h * .02)] = 0  # The waist line of the row above can spill over.
    solid = [c[..., 3] > 60 for c in cells]
    if any(s.mean() < .1 for s in solid):
        sys.exit("One of the 14 cells is empty.")

    # The same crop and scale for every cell: waist at the bottom edge, body in the middle.
    bottom = max(np.flatnonzero(s.any(1))[-1] for s in solid) + 1
    top = min(np.flatnonzero(s.any(1))[0] for s in solid)
    xs = np.flatnonzero(solid[0][-int(h * .2):].any(0))
    centre = (xs[0] + xs[-1]) / 2
    spans = [np.flatnonzero(s.sum(0) > 3) for s in solid[:10]]
    reach = max(max(centre - s[0], s[-1] - centre) for s in spans)
    scale = min((H - 8) / (bottom - top), (W - 8) / (2 * reach))
    box = (centre - W / scale / 2, bottom - H / scale, centre + W / scale / 2, bottom)

    out = ROOT / "host/characters" / name
    if out.exists():
        shutil.rmtree(out)
    shutil.rmtree(ROOT / "work/.host" / who, ignore_errors=True)
    out.mkdir(parents=True)
    frames = {}
    for i, cell in enumerate(cells):
        f = Image.fromarray(cell).transform((W, H), Image.EXTENT, box, Image.BICUBIC)
        key = f"{MOODS[i // 2]}-{i % 2 + 1}"
        frames[key] = draw_mouth(f, *mouth) if mouth and key == "happy-1" else f
        frames[key].save(out / f"{key}.webp", quality=92, method=6)

    a, b = (np.asarray(frames[k]).astype(int)[..., :3] for k in ("idle-1", "happy-1"))
    _, dx, dy = min((np.abs(a[200:700:3, 280:680:3] - np.roll(b, (dy, dx), (0, 1))[200:700:3, 280:680:3]).mean(), dx, dy)
                    for dx in range(-20, 21, 2) for dy in range(-20, 21, 2))
    faces = Image.new("RGBA", (880, 460), (128, 128, 128, 255))
    for x, key in ((0, "idle-1"), (440, "happy-1")):
        faces.alpha_composite(frames[key].crop((260, 300, 700, 760)), (x, 0))
    (ROOT / "work/.host").mkdir(parents=True, exist_ok=True)
    faces.save(ROOT / f"work/.host/{who}-faces.png")
    print(f"14 frames in host/characters/{name}, enlarged {scale:.1f}x" + (". That is soft: use a bigger sheet if you have one" if scale > 2.6 else ""))
    print(f'Happy frame offset, the last two numbers of "mouth": {dx // 2}, {dy // 2}')
    print(f"To find the mouth, open work/.host/{who}-faces.png. Its corner is 130,150 and every 2 pixels are 1 unit")


main()
