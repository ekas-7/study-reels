"""Speaks every beat with the local Kokoro voices and saves word timings and a mouth track.

usage: voice.py work/notes [reel ids...]
Lines are cached by their text and voice settings, so changing one line re-speaks one line.
"""
import hashlib, json, os, pathlib, subprocess, sys

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
import numpy as np
import soundfile as sf

RATE, MOUTH_FPS = 24000, 12
work = pathlib.Path(sys.argv[1])
config = json.loads(pathlib.Path("config.json").read_text())
script = json.loads((work / "script.json").read_text())
say_as = config.get("say_as", {})
cache = work / "voice"
cache.mkdir(exist_ok=True)
model = None


def voice_for(reel, beat):
    name = reel.get("voices") or script.get("voices") or config["voices"]
    if name not in config["voice_sets"]:
        sys.exit(f"Unknown voices {name!r}. config.json has: {', '.join(config['voice_sets'])}")
    who = beat.get("who", "lead")
    if who not in ("lead", "partner"):
        sys.exit(f'Reel {reel["id"]}: "who" must be "lead" or "partner", not {who!r}')
    v = config["voice_sets"][name]
    if name == "cast":  # Each host keeps her own voice, whoever she is paired with.
        host = reel.get(role := "host" if who == "lead" else "partner") or script.get(role) or config[role]
        v = {who: config["hosts"].get(host, {}).get("voice") or config["voice_sets"]["anime"][who]}
    return v[who]


def raise_pitch(audio, semitones):
    """Higher and younger, at the same length: play it faster, then stretch it back."""
    if not semitones:
        return audio
    k = 2 ** (semitones / 12)
    done = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-af",
                           f"asetrate={RATE * k:.0f},aresample={RATE},atempo={1 / k:.5f}", "-f", "f32le", "-"],
                          input=audio.tobytes(), capture_output=True, check=True)
    return np.frombuffer(done.stdout, np.float32).copy()


def speak(text, voice, speed):
    global model
    if model is None:
        from mlx_audio.tts.utils import load_model
        model = load_model("mlx-community/Kokoro-82M-bf16")
    # Japanese voices still read English here, which is what gives them their accent.
    pipeline = model._get_pipeline(voice[0] if voice[0] in "ab" else "a")
    audio, words, offset = [], [], 0.0
    for r in pipeline(text, voice=voice, speed=speed):
        chunk = np.array(r.audio, dtype=np.float32).reshape(-1)
        for t in r.tokens or []:
            if t.start_ts is None or t.end_ts is None:
                continue
            if words and not words[-1]["space"]:  # Glue punctuation and split words back together.
                words[-1]["text"] += t.text
                words[-1]["end"] = offset + t.end_ts
                words[-1]["space"] = bool(t.whitespace)
            else:
                words.append({"text": t.text, "start": offset + t.start_ts, "end": offset + t.end_ts, "space": bool(t.whitespace)})
        audio.append(chunk)
        offset += len(chunk) / RATE
        if words:
            words[-1]["space"] = True
    if not audio:
        sys.exit(f"The voice said nothing for: {text}")
    return np.concatenate(audio), words


def trim(audio, words):
    loud = np.where(np.abs(audio) > .006)[0]
    a = max(0, loud[0] - int(.03 * RATE))
    b = min(len(audio), loud[-1] + int(.08 * RATE))
    end = (b - a) / RATE
    for w in words:
        w["start"] = round(min(max(0, w["start"] - a / RATE), end), 3)
        w["end"] = round(min(max(w["start"], w["end"] - a / RATE), end), 3)
    return audio[a:b], words


def mouth(audio):
    n = RATE // MOUTH_FPS
    level = np.array([np.sqrt(np.mean(audio[i:i + n] ** 2)) for i in range(0, len(audio), n)])
    gate = max(.012, np.percentile(level, 90) * .38)
    out, run = [], 0
    for v in level:  # Never hold the mouth open more than 3 steps, so long vowels still flap.
        is_open = v > gate and run < 3
        run = run + 1 if is_open else 0
        out.append(int(is_open))
    return out


made = 0
for reel in script["reels"]:
    if len(sys.argv) > 2 and reel["id"] not in sys.argv[2:]:
        continue
    for i, beat in enumerate(reel["beats"], 1):
        text = beat["say"]
        spoken = beat.get("say_as", text)
        for written, sound in say_as.items():
            spoken = spoken.replace(written, sound)
        v = voice_for(reel, beat)
        key = hashlib.sha1(json.dumps([text, spoken, v["voice"], v["pitch"], v["speed"], 3]).encode()).hexdigest()[:16]
        beat_wav = cache / f"{key}.wav"
        if not beat_wav.exists() or not beat_wav.with_suffix(".json").exists():
            audio, words = speak(spoken, v["voice"], v["speed"])
            audio, words = trim(raise_pitch(audio, v["pitch"]), words)
            shown = text.split()
            if len(shown) != len(words) or spoken != text:
                # Captions always show the written line, spread over the spoken timings.
                ends = [w["end"] for w in words]
                starts = [w["start"] for w in words]
                pick = lambda seq, k: seq[min(len(seq) - 1, int(k * len(seq) / len(shown)))]
                words = [{"text": t, "start": pick(starts, k), "end": pick(ends, k)} for k, t in enumerate(shown)]
            else:
                words = [{"text": t, "start": w["start"], "end": w["end"]} for t, w in zip(shown, words)]
            peak = np.abs(audio).max()
            sf.write(beat_wav, audio * (.8 / peak), RATE)
            beat_wav.with_suffix(".json").write_text(json.dumps(
                {"text": text, "duration": len(audio) / RATE, "words": words, "mouth": mouth(audio * (.8 / peak)), "mouth_fps": MOUTH_FPS}))
            made += 1
        beat["_key"] = key
index = {r["id"]: [b["_key"] for b in r["beats"]] for r in script["reels"] if all("_key" in b for b in r["beats"])}
path = work / "voice.json"
old = json.loads(path.read_text()) if path.exists() else {}
path.write_text(json.dumps({**old, **index}, indent=1))
print(f"Voice ready for {len(index)} reels ({made} new lines spoken)")
