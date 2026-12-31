"""Sets a finished reel's loudness to config.json's "loudness" (LUFS), without touching the picture.

usage: loud.py reel.mp4
"""
import json, pathlib, re, subprocess, sys

path = pathlib.Path(sys.argv[1])
target = json.loads((pathlib.Path(__file__).resolve().parent.parent / "config.json").read_text())["loudness"]


def measure(chain):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", chain + "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True, check=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])


gain = target - measure("")
for _ in range(3):  # The limiter takes a little back, so correct for it.
    chain = f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=0"
    off = target - measure(chain + ",")
    if abs(off) < .3:
        break
    gain += off
tmp = path.with_suffix(".loud.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-c:v", "copy", "-af", chain, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", tmp], check=True)
tmp.replace(path)
