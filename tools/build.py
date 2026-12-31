"""Turns script.json + voice into one HyperFrames project per reel: work/<name>/reels/<id>/

usage: build.py work/notes [reel ids...]
"""
import html, json, pathlib, re, shutil, subprocess, sys, wave
import numpy as np
import scenes

ROOT = pathlib.Path(__file__).resolve().parent.parent
RATE, GAP, REPLY_GAP, LEAD, TAIL = 24000, .26, .14, .12, .9  # A reply comes in faster than the next thought.
MOODS = ["thinking", "working", "worried", "sleepy", "patted"]
esc = lambda s: html.escape(str(s), quote=True)


# ---------- cards ----------

def reveal(text):
    return f'<span class="rv">{text}</span>'


def rich(s):
    """**word** becomes a highlighted word."""
    return re.sub(r"\*\*(.+?)\*\*", r"<mark>\1</mark>", esc(s))


def card_html(c, figures):
    """Returns (html, reveal texts). Each element with data-r appears when the voice reaches it."""
    kind, texts, parts = c["type"], [], []

    def r(tag, cls, inner, text):
        texts.append(text)
        return f'<{tag} class="{cls}" data-r="{len(texts) - 1}">{inner}</{tag}>'

    if c.get("title"):
        parts.append(f'<h2>{rich(c["title"])}</h2>')
    if kind == "title":
        parts = [f'<h1>{rich(c["text"])}</h1>']
        if c.get("sub"):
            parts.append(r("p", "sub", rich(c["sub"]), c["sub"]))
    elif kind in ("points", "steps"):
        tag = "ol" if kind == "steps" else "ul"
        rows = "".join(r("li", "", f'<b class="n">{i if kind == "steps" else ""}</b><span>{rich(x)}</span>', x)
                       for i, x in enumerate(c["items"], 1))
        parts.append(f"<{tag}>{rows}</{tag}>")
    elif kind == "number":
        parts.append(r("div", "big", rich(c["value"]), c["value"]))
        parts.append(r("p", "sub", rich(c["label"]), c["label"]))
    elif kind == "define":
        parts.append(f'<h1 class="term">{rich(c["term"])}</h1>')
        parts.append(r("p", "sub", rich(c["text"]), c["text"]))
    elif kind == "formula":
        parts.append(r("div", "formula", rich(c["text"]), c["text"]))
        for x in c.get("legend", []):
            parts.append(r("p", "legend", rich(x), x))
    elif kind == "compare":
        for side, cls in ((c["left"], "a"), (c["right"], "b")):
            body = "".join(f"<p>{rich(x)}</p>" for x in side["items"])
            parts.append(r("div", f"side {cls}", f'<h3>{rich(side["title"])}</h3><div>{body}</div>', side["title"]))
    elif kind == "table":
        head = "".join(f"<th>{rich(x)}</th>" for x in c["head"])
        rows = "".join(r("tr", "", "".join(f"<td>{rich(x)}</td>" for x in row), row[0]) for row in c["rows"])
        parts.append(f"<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>")
    elif kind == "figure":
        figures.append(c["src"])
        parts.append(f'<img class="fig" src="assets/{pathlib.Path(c["src"]).name}" alt="">')
        if c.get("caption"):
            parts.append(r("p", "legend", rich(c["caption"]), c["caption"]))
    else:
        sys.exit(f"Unknown card type: {kind}")
    return "".join(parts), texts


def key(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())[:5]


def reveal_times(texts, words, start, length, shown=()):
    """When the voice first says a word of each item; otherwise spread evenly. Items the last card already had come at once."""
    small = {"the", "and", "for", "with", "that", "this", "your", "you", "are", "from", "one", "its"}
    out, last = [], start - .2
    keys = [{key(w) for w in re.findall(r"[\w.]+", text) if len(w) > 2 or w.isdigit()} - small for text in texts]
    for i in range(len(texts)):
        if texts[i] in shown:
            out.append(round(start, 3))
            continue
        # Only words that tell this item apart from the others can trigger it.
        want = keys[i] - set().union(*(k for j, k in enumerate(keys) if j != i))
        fallback = start + length * (i + .3) / max(1, len(texts)) * .85
        hit = next((start + w["start"] - .12 for w in words
                    if key(w["text"]) in want and start + w["start"] - .12 > last + .15), fallback)
        t = min(max(hit, last + .2), start + length - .5)
        out.append(round(max(t, start), 3))
        last = t
    return out


# ---------- sound ----------

def read_wav(path):
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def write_wav(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def music(seconds, seed):
    """A soft synthesised chord loop, made here so there is nothing to license."""
    rng, n = np.random.default_rng(seed), int(seconds * RATE)
    out = np.zeros(n + RATE * 4, np.float32)
    beat = 60 / 84
    chords = [(57, 60, 64, 67), (53, 57, 60, 64), (48, 55, 59, 64), (55, 59, 62, 66)]

    def note(at, midi, length, gain, bright):
        t = np.arange(int(length * RATE)) / RATE
        f = 440 * 2 ** ((midi - 69) / 12)
        s = np.sin(2 * np.pi * f * t) + bright * np.sin(4 * np.pi * f * t) * np.exp(-3 * t)
        s *= np.minimum(1, t / .012) * np.exp(-2.2 * t / length) * np.minimum(1, (length - t) / .1)
        i = int(at * RATE)
        s = s[:max(0, len(out) - i)]
        out[i:i + len(s)] += (gain * s).astype(np.float32)

    for bar in range(int(seconds / (4 * beat)) + 1):
        chord, t0 = chords[bar % 4], bar * 4 * beat
        note(t0, chord[0] - 12, 3.2 * beat, .20, .1)
        for k, m in enumerate(chord):
            note(t0 + .02 * k, m, 3.8 * beat, .07, .25)
        for step in (1.5, 2, 3, 3.5):
            note(t0 + step * beat, int(rng.choice(chord)) + 12, 1.2 * beat, .05, .4)
    out = out[:n]
    fade = np.minimum(1, np.minimum(np.arange(n) / (.4 * RATE), np.arange(n)[::-1] / (1.2 * RATE)))
    return out * fade / max(.01, np.abs(out).max()) * .8


def pop():
    t = np.arange(int(.14 * RATE)) / RATE
    return .5 * np.sin(2 * np.pi * (520 * t + 1800 * t ** 2)) * np.exp(-30 * t) * np.minimum(1, t / .003)


# ---------- host ----------

def host_frames(who, out, rig):
    """Enlarge the frames once with a clean filter; keep them for later reels."""
    src = next(iter(sorted((ROOT / "host/characters" / who).glob("*/idle-1.*"))), pathlib.Path("none")).parent
    cache = ROOT / "work/.host" / who
    if not any(src.glob("idle-1.*")):
        sys.exit(f"No sprites for host {who} in host/characters/{who}/<outfit>/")
    cache.mkdir(parents=True, exist_ok=True)
    jobs = []
    for f in src.glob("*-[12].*"):
        big = cache / f"{f.stem}.png"
        if not big.exists():
            jobs.append(subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf",
                                          "scale=940:-2:flags=lanczos,unsharp=5:5:0.6:5:5:0.0", str(big)]))
    if any(j.wait() for j in jobs):
        sys.exit("ffmpeg could not enlarge the host frames")
    names = ["idle-1", "idle-2", "happy-1"] + [f"{m}-1" for m in MOODS]
    for n in names:
        shutil.copy(cache / f"{n}.png", out / f"{rig}-{n}.png")
    return names


def rig_html(rig, names, m, first):
    """One host: a stack of poses, plus the two mouth patches."""
    imgs = "".join(f'<img id="{rig}-pose-{x}" class="pose" src="assets/{rig}-{x}.png" alt="">' for x in names)
    if m:
        clip = f'clip-path:ellipse({m["rx"]}px {m["ry"]}px at {m["x"]}px {m["y"]}px)'
        clip2 = f'clip-path:ellipse({m["rx"]}px {m["ry"]}px at {m["x"] - m["dx"]}px {m["y"] - m["dy"]}px)'
        imgs += f'<img id="{rig}-mouth-happy-1" class="pose" style="{clip2};left:{m["dx"]}px;top:{m["dy"]}px" src="assets/{rig}-happy-1.png" alt="">'
        imgs += f'<img id="{rig}-mouth-idle-1" class="pose" style="{clip};left:{-m["dx"]}px;top:{-m["dy"]}px" src="assets/{rig}-idle-1.png" alt="">'
    return f'<div id="{rig}" class="rig" style="opacity:{int(first)}" data-layout-ignore>{imgs}</div>'


def host_script(beats, rig, flap):
    """Which picture is up when: a pose at the start of a beat, then talking; blinks between."""
    js = []
    show = lambda t, name: js.append(f'pose("{rig}","{name}",{t:.3f});')
    for i, b in enumerate(beats):
        if b["who"] != rig:
            continue
        if i and beats[i - 1]["who"] != rig:
            js.append(f'swap("{rig}",{b["start"]:.3f});')
        t, end, mood = b["start"], b["end"], b["mood"]
        lean = [-1.1, .9, -.6, 1.2][i % 4]
        js.append(f'take("{rig}",{t:.3f},{lean});')
        talk = t
        base = "happy-1" if mood == "happy" else "idle-1"
        if mood in MOODS:
            show(t, f"{mood}-1")
            talk = min(end, t + 1.9) if end - t > 2.8 else end
            if talk < end:
                js.append(f'take("{rig}",{talk:.3f},{-lean / 2});')
        if talk < end:
            show(talk, base)
            blink = talk + 1.3
            while blink < end - .4:
                show(blink, "idle-2")
                show(blink + .11, base)
                blink += 2.7 + (len(js) * 7 % 13) / 10
        # Lips: patch only the mouth from the other frame.
        if flap and talk < end:
            opening, step = ("happy-1", "idle-1") if base == "idle-1" else ("idle-1", "happy-1"), 1 / b["mouth_fps"]
            patch, last = f"{rig}-mouth-{opening[0]}", None
            for k, is_open in enumerate(b["mouth"]):
                at = b["voice"] + k * step
                if at < talk:
                    continue
                on = int(is_open) if base == "idle-1" else 1 - int(is_open)
                if on != last:
                    js.append(f'lip("{patch}",{on},{at:.3f});')
                    last = on
            js.append(f'lip("{patch}",{0 if base == "idle-1" else 1},{max(talk, b["voice_end"]):.3f});')
            js.append(f'lip("{patch}",0,{end - .001:.3f});')
    return "\n".join(js)


# ---------- reel ----------

def mouth_patch(config, name):
    m = config["hosts"][name].get("mouth")  # x, y, half width, half height, happy frame's offset, in 480 px sprite pixels
    return m and dict(zip(("x", "y", "rx", "ry", "dx", "dy"), (round(v * 940 / 480, 1) for v in m)))


def finish(out, rid, who, cast, beats, duration, config, extra=""):
    (out / "hyperframes.json").write_text(json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "authoringSkill": "hyperframes"}))
    (out / "timeline.json").write_text(json.dumps({"duration": duration, "host": who, "cast": cast, "beats": [
        {"start": b["start"], "end": b["end"], "who": b["who"], "say": b["say"], "card": b.get("card", {}), "shots": b.get("shots", []), "covers": b.get("covers", [])} for b in beats]}, indent=1))
    note = "  LONG: split it" if duration > config["max_seconds"] else ""
    print(f"reel {rid}: {duration:5.1f}s, {len(beats)} beats, {" + ".join(cast.values())}{extra}{note}")


def build(work, script, reel, voice, config, total):
    rid, out = reel["id"], work / "reels" / reel["id"]
    assets = out / "assets"
    if out.exists():
        for d in (assets, out / "compositions"):
            shutil.rmtree(d, ignore_errors=True)
    assets.mkdir(parents=True, exist_ok=True)
    (out / "compositions").mkdir(exist_ok=True)
    who = reel.get("host") or script.get("host") or config["host"]
    cast = {"lead": who, "partner": reel.get("partner") or script.get("partner") or config["partner"]}
    if not any(b.get("who") == "partner" for b in reel["beats"]):
        del cast["partner"]
    for name in cast.values():
        if name not in config["hosts"]:
            sys.exit(f"Reel {rid}: no host called {name!r} in config.json")
    theme = config["hosts"][who]

    beats, track, t = [], [], LEAD
    for b, k in zip(reel["beats"], voice[rid], strict=True):
        v = json.loads((work / "voice" / f"{k}.json").read_text())
        if v["text"] != b["say"]:
            sys.exit(f"Reel {rid}: the voice is out of date, run voice.py first")
        role = b.get("who", "lead")
        if beats and beats[-1]["who"] != role:
            t += REPLY_GAP - GAP
        beats.append({**b, "who": role, "start": t if beats else 0, "voice": t, "voice_end": t + v["duration"], "mood": b.get("mood", "idle"),
                      "words": v["words"], "mouth": v["mouth"], "mouth_fps": v["mouth_fps"], "wav": work / "voice" / f"{k}.wav"})
        t += v["duration"] + GAP + b.get("hold", 0)
    duration = round(t - GAP + TAIL, 2)
    for a, b in zip(beats, beats[1:]):
        a["end"] = b["start"]
    beats[-1]["end"] = duration

    speech = np.zeros(int(duration * RATE) + 1, np.float32)
    for b in beats:
        x, i = read_wav(b["wav"]), int(b["voice"] * RATE)
        speech[i:i + len(x)] += x[:len(speech) - i]
    write_wav(assets / "voice.wav", speech)
    write_wav(assets / "music.wav", music(duration, int(re.sub(r"\D", "", rid) or 1)))
    write_wav(assets / "pop.wav", pop())
    shutil.copy(ROOT / "template/gsap.min.js", assets / "gsap.min.js")

    if (reel.get("style") or script.get("style") or config["style"]) == "scenes":
        rigs, flaps = {}, {}
        for rig, name in cast.items():
            m = mouth_patch(config, name)
            rigs[rig], flaps[rig] = rig_html(rig, host_frames(name, assets, rig), m, True), bool(m)
        fill = {"DURATION": f"{duration:.2f}", "TITLE": esc(reel["title"]), "MUSIC": str(config["music_volume"]),
                **{k.upper(): theme[k] for k in ("accent", "accent2", "paper", "ink")}}
        places = reel.get("places") or script.get("places") or ["paper"]
        n = scenes.write(sys.modules[__name__], work, out, beats, duration, places, rigs, flaps, fill)
        finish(out, rid, who, cast, beats, duration, config, f", {n} shots")
        return

    # Cards. A beat with no card keeps the previous one up.
    groups, figures = [], []
    for b in beats:
        if b.get("card") or not groups:
            if not b.get("card"):
                sys.exit(f"Reel {rid}: the first beat needs a card")
            groups.append({"card": b["card"], "start": b["start"], "beats": [b]})
        else:
            groups[-1]["beats"].append(b)
    cards, card_js, pops, shown = [], [], [], []
    for i, g in enumerate(groups):
        end = g["beats"][-1]["end"]
        body, texts = card_html(g["card"], figures)
        words = [{**w, "start": w["start"] + b["voice"] - g["start"]} for b in g["beats"] for w in b["words"]]
        times = reveal_times(texts, words, g["start"], end - g["start"], shown)
        shown = texts
        if times and "<h1" not in body and "<h2" not in body:  # Nothing else on the card: never leave it blank.
            times[0] = min(times[0], round(g["start"] + .9, 3))
        if i == 0:  # The first frame is the thumbnail, so it is complete from the start.
            times = [0] * len(times)
        else:
            card_js.append(f'enter("#card-{i}",{g["start"]:.3f});')
            pops.append(g["start"])
        for n, at in enumerate(times):
            if at > 0:
                card_js.append(f'reveal("#card-{i} [data-r=\\"{n}\\"]",{at:.3f});')
        cards.append(f'<div id="card-{i}-clip" class="clip slot" data-start="{g["start"]:.3f}" data-duration="{end - g["start"]:.3f}" data-track-index="0">'
                     f'<div id="card-{i}" class="card k-{g["card"]["type"]}"><div class="in">{body}</div></div></div>')
    for f in figures:
        shutil.copy(work / f, assets / pathlib.Path(f).name)

    # Captions: up to 4 words, split at punctuation and pauses.
    caps, cap_js, n = [], [], 0
    for b in beats:
        group = []
        ws = b["words"]
        for j, w in enumerate(ws):
            group.append(w)
            nxt = ws[j + 1] if j + 1 < len(ws) else None
            chars = sum(len(x["text"]) + 1 for x in group)
            if (nxt is None or len(group) == 4 or re.search(r"[.!?,:;]$", w["text"]) and len(group) > 1
                    or nxt["start"] - w["end"] > .2 or chars + len(nxt["text"]) > 21):
                s = b["voice"] + group[0]["start"]
                e = b["voice"] + (nxt["start"] if nxt and nxt["start"] - w["end"] < .5 else w["end"] + .12)
                e = max(e, s + .12)
                spans = " ".join(f'<span id="w{n}-{q}">{esc(x["text"])}</span>' for q, x in enumerate(group))
                size = 66 if chars < 20 else 56 if chars < 25 else 46
                caps.append(f'<div id="cap-{n}" class="clip cap" style="font-size:{size}px" data-start="{s:.3f}" data-duration="{e - s:.3f}" data-track-index="0"><div>{spans}</div></div>')
                for q, x in enumerate(group):
                    cap_js.append(f'say("{config["hosts"][cast[b["who"]]]["accent"]}","#w{n}-{q}",{b["voice"] + x["start"]:.3f},{b["voice"] + x["end"]:.3f});')
                n += 1
                group = []

    rigs, moves = [], []
    for rig, name in cast.items():
        m = mouth_patch(config, name)
        rigs.append(rig_html(rig, host_frames(name, assets, rig), m, rig == beats[0]["who"]))
        moves.append(host_script(beats, rig, bool(m)))
    fill = {
        "DURATION": f"{duration:.2f}", "CARDS": "\n".join(cards), "CARD_JS": "\n".join(card_js), "CAPS": "\n".join(caps),
        "CAP_JS": "\n".join(cap_js), "HOST_IMGS": "".join(rigs), "HOST_JS": "\n".join(moves),
        "TITLE": esc(reel["title"]), "CREDIT": esc(f'{int(rid) if rid.isdigit() else rid} of {total}'),
        "BARS": "" if not config.get("series_bars") else "".join(f'<i class="{"on" if x["id"] == rid else "done" if done else ""}"></i>'
                        for x, done in zip(script["reels"], [y["id"] < rid for y in script["reels"]])),
        "MUSIC": str(config["music_volume"]),
        "POPS": "\n".join(f'<audio id="pop-{i}" src="assets/pop.wav" data-start="{max(0, p):.3f}" data-duration="0.14" data-volume="0.22" data-track-index="5"></audio>' for i, p in enumerate(pops)),
        **{k.upper(): theme[k] for k in ("accent", "accent2", "paper", "ink")},
    }
    for name in ("index.html", "compositions/cards.html", "compositions/host.html", "compositions/captions.html"):
        text = (ROOT / "template" / pathlib.Path(name).name).read_text()
        text = re.sub(r"\{\{(\w+)\}\}", lambda x: fill[x[1]], text)
        (out / name).write_text(text)
    finish(out, rid, who, cast, beats, duration, config)


def main():
    work = pathlib.Path(sys.argv[1])
    config = json.loads((ROOT / "config.json").read_text())
    script = json.loads((work / "script.json").read_text())
    voice = json.loads((work / "voice.json").read_text())
    for reel in script["reels"]:
        if len(sys.argv) < 3 or reel["id"] in sys.argv[2:]:
            build(work, script, reel, voice, config, len(script["reels"]))


main()
