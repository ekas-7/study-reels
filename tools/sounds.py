"""Real recorded sounds for the reels, from template/sounds/ (all CC0, listed in its SOURCES.md).

The files are already trimmed and levelled. track() places the effects; music() lays the loop under the voice.
"""
import pathlib, wave

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent.parent / "template/sounds"
RATE = 48000                     # effects
WHOOSH_PEAK, WHOOSH_LATE = .3, .16  # where a whoosh file is loudest, and where that should land after its cue
CLIMB = .4                       # ticks and pops closer together than this rise in pitch
MUSIC_RMS = .2023                # before config.json's "music_volume"


def load(name):
    with wave.open(str(HERE / f"{name}.wav")) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def takes(name):
    return [load(p.stem) for p in sorted(HERE.glob(f"{name}-*.wav"))]


def pitch(x, semitones):
    return np.interp(np.arange(0, len(x) - 1, 2 ** (semitones / 12)), np.arange(len(x)), x).astype(np.float32)


def track(sounds, duration):
    """sounds: (seconds, name) pairs. A name's takes play in turn, so the same one never repeats back to back."""
    out, files, count, run, last = np.zeros(int(duration * RATE) + 1, np.float32), {}, {}, 0, -9
    for at, name in sorted(sounds):
        files.setdefault(name, takes(name))
        if not files[name]:
            raise SystemExit(f"No sound called {name!r} in {HERE}")
        n = count[name] = count.get(name, -1) + 1
        x = files[name][n % len(files[name])]
        run, last = run + 1 if at - last < CLIMB else 0, at
        if name in ("tick", "pop"):
            x = pitch(x, min(8, run))
        i = int((at + WHOOSH_LATE - WHOOSH_PEAK if name == "whoosh" else at) * RATE)
        x, i = x[max(0, -i):], max(0, i)
        x = x[:max(0, len(out) - i)]
        out[i:i + len(x)] += x
    return out


def stops(beats):
    """Where the music goes silent: while a question waits for its answer, and under the line before the last one."""
    out = [(b["voice_end"] + .1, b["end"]) for b in beats[:-1] if b["end"] - b["voice_end"] > .8]
    if len(beats) > 3:
        b = beats[-2]
        out.append((max(b["start"], b["end"] - 2.5), b["end"]))
    return sorted(out)


def music(duration, speech, beats, rate):
    """The loop, a little quieter under the voice. It starts again from its first bar after each stop."""
    loop, n = load("music"), int(duration * rate)
    out, at = np.zeros(n, np.float32), 0
    for a, b in stops(beats) + [(duration, duration)]:
        i, m = int(at * rate), int((a - at) * rate)
        if m > .3 * rate:
            x, f = np.tile(loop, m // len(loop) + 1)[:m].copy(), int(.12 * rate)
            x[-f:] *= np.linspace(1, 0, f)
            x[:rate // 200] *= np.linspace(0, 1, rate // 200)
            x = x[:n - i]
            out[i:i + len(x)] = x
        at = max(at, b)
    out[-rate:] *= np.linspace(1, 0, rate)
    hop = rate // 100
    x = np.pad(speech, (0, max(0, n - len(speech))))[:n]
    talking = [np.sqrt((x[i:i + 6 * hop] ** 2).mean()) > .01 for i in range(0, n, hop)]
    talking = np.convolve(talking, np.ones(25) / 25, "same")
    out *= 10 ** (-3 / 20 * np.interp(np.arange(n), np.arange(len(talking)) * hop, talking))
    return out * MUSIC_RMS / np.sqrt((loop ** 2).mean())
