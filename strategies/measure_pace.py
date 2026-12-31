#!/usr/bin/env python3
"""How often does the picture change? Usage: python3 strategies/measure_pace.py reel.mp4 [more.mp4 ...]

Looks at the first 30 s, 9 small grey frames a second. A "picture change" is 4% or more of the frame
changing at once, counted at most every 0.35 s. The viral reels in viral-reels.csv were measured the same way.
"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor

W, H, FPS, SECONDS = 54, 96, 9, 30


def measure(path):
    length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                  capture_output=True, text=True, check=True).stdout)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-t", str(SECONDS), "-i", path, "-vf",
                          f"fps={FPS},scale={W}:{H},format=rgb24", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    size = W * H * 3
    frames = [[(f[i] * 3 + f[i + 1] * 6 + f[i + 2]) / 10 for i in range(0, size, 3)]
              for f in (raw[k:k + size] for k in range(0, len(raw) - size + 1, size))]
    changes = []
    for k in range(1, len(frames)):
        share = 100 * sum(abs(a - b) > 30 for a, b in zip(frames[k], frames[k - 1])) / (W * H)
        if share >= 4 and (not changes or k / FPS - changes[-1] >= 0.35):
            changes.append(k / FPS)
    seen = min(length, SECONDS)
    marks = [0, *changes, seen]
    still = max(b - a for a, b in zip(marks, marks[1:]))
    return path, length, len(changes) / seen * 10, still


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    print(f"{'length':>7} {'changes/10s':>12} {'longest still':>14}  file")
    with ThreadPoolExecutor(4) as pool:
        for path, length, rate, still in pool.map(measure, sys.argv[1:]):
            print(f"{length:6.1f}s {rate:12.1f} {still:13.1f}s  {path}")
