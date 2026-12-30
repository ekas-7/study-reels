"""Makes a small or soft sprite sheet 4 times larger with Real-ESRGAN's anime model, keeping the outline clean.

usage: enlarge_sheet.py sheet.png big.png        then: add_host.py big.png name/outfit

./setup.sh --upscaler downloads Real-ESRGAN into work/.tools/.
"""
import pathlib, subprocess, sys, tempfile
import numpy as np
from PIL import Image

TOOL = pathlib.Path(__file__).resolve().parent.parent / "work/.tools/realesrgan-ncnn-vulkan"


def around(x):
    return sum(np.roll(x, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    if not TOOL.exists():
        sys.exit("Real-ESRGAN is missing. Run ./setup.sh --upscaler")
    sheet = Image.open(sys.argv[1]).convert("RGBA")
    px = np.asarray(sheet)
    # The enlarger ignores transparency, so first spread the edge colours outward: no fringe appears around the hair.
    known = (px[..., 3] > 12).astype(float)
    rgb = px[..., :3] * known[..., None]
    for _ in range(16):
        near, count = around(rgb), around(known)
        new = (known == 0) & (count > 0)
        rgb[new] = near[new] / count[new][:, None]
        known[new] = 1
    rgb[known == 0] = rgb[known == 1].mean(0)
    with tempfile.TemporaryDirectory() as tmp:
        small, big = f"{tmp}/small.png", f"{tmp}/big.png"
        Image.fromarray(rgb.astype(np.uint8)).save(small)
        done = subprocess.run([TOOL, "-i", small, "-o", big, "-n", "realesrgan-x4plus-anime", "-s", "4", "-m", TOOL.parent / "models"],
                              capture_output=True, text=True)
        if done.returncode or not pathlib.Path(big).exists():
            sys.exit(f"Real-ESRGAN failed:\n{done.stderr[-800:]}")
        out = Image.open(big).convert("RGB")
    alpha = sheet.getchannel("A").resize(out.size, Image.BICUBIC)
    out.putalpha(alpha.point(lambda v: max(0, min(255, round((v - 64) * 255 / 128)))))  # Bring the soft edge back to crisp.
    out.save(sys.argv[2], compress_level=1)
    print(f"{sys.argv[2]}: {out.width} x {out.height}")


main()
