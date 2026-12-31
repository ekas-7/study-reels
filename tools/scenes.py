"""The "scenes" style: every beat is cut into shots, each with its own framing, place, things and transition.

build.py calls write() unless the style is "cards". The format is in docs/SCRIPT.md.
"""
import pathlib, re, shutil, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
MOODS = ["thinking", "working", "worried", "sleepy", "patted"]
# Where she stands: centre x, bottom y, size, tilt, then the caption's height for that framing.
FRAMING = {"close": (540, 2010, 1.7, 0, 1330), "mid": (540, 1938, 1.0, 0, 1470), "left": (330, 1935, .76, 0, 990), "right": (730, 1935, .76, 0, 990),
           "peek": (540, 2230, .95, 0, 1080), "none": (540, 1938, 1.0, 0, 1330)}
DUO = {"partner": (285, 1935, .68, -2), "lead": (795, 1935, .68, 2)}
ENTER = ("cut", "whip", "zoom", "blur")
FRONT = ("headline", "stamp")
CARDS = ("title", "points", "steps", "number", "define", "formula", "compare", "table", "figure")  # Drawn by build.card_html().
CUT_LEAD = .05  # Pictures change just before the word that causes them.


def find_word(beat, at, after, key):
    """The time the voice says `at` in this beat, after an earlier shot."""
    for w in beat["words"]:
        t = beat["voice"] + w["start"] - CUT_LEAD
        if key(w["text"]) == key(at) and t > after + .1:
            return t
    sys.exit(f'No word {at!r} after the previous shot in: {beat["say"]}')


def direct(b, i, beats, places, state):
    """Shots for a beat that has none written: her face for hooks and reactions, beside the card when there is one."""
    card, words, mood = b.get("card"), b["words"], b["mood"]
    turn = ("whip", "cut", "blur", "zoom")[i % 4] if i else "cut"
    if card:
        state.update(card=None if card["type"] == "title" else card, n=state["n"] + 1)
    here, away = places[state["n"] % len(places)], places[(state["n"] + 1) % len(places)]
    side = lambda: ("left", "right")[state.update(side=state["side"] + 1) or state["side"] % 2]
    if i == 0:
        text = card and card["type"] == "title"
        return [{"look": "close", "place": "burst", "move": "push", "show": [{"type": "headline", "lines": [card["text"].replace("**", "")]}] if text else []}]
    if card and card["type"] == "title":
        return [{"look": "mid", "enter": turn, "place": here, "show": [card]}]
    if not state["card"] or not card and len(words) <= 7:
        return [{"look": "close", "enter": turn, "place": "burst" if mood in ("patted", "happy") else away, "move": "push"}]
    beside = {"place": here, "show": [state["card"]]}
    # A long line starts on her face and cuts to the card at a pause, or halfway.
    pauses = [w for w, before in zip(words[2:-2], words[1:]) if before["text"][-1] in ".,:!?"]
    if len(words) >= 9 and (b["voice"] + (cut := (pauses or words[len(words) // 2:])[0])["start"] - b["start"]) > .7:
        return [{"look": "close", "enter": turn, "place": "burst" if mood == "patted" else away}, {**beside, "at": cut["text"], "look": side(), "mood": "idle", "enter": "cut"}]
    return [{**beside, "look": side(), "enter": turn if card else "cut"}]


def shots_of(beats, duration, key, places):
    shots, state = [], {"card": None, "n": -1, "side": 0}
    for n, b in enumerate(beats):
        for i, s in enumerate(b.get("shots") or direct(b, n, beats, places, state)):
            start = b["start"] if i == 0 else find_word(b, s["at"], shots[-1]["start"], key)
            old = shots[-1] if shots else {"place": places[0], "show": []}
            shot = {"look": "close", "enter": "cut", "place": old["place"], "show": [], **s,
                    "start": round(start, 3), "beat": b, "who": s.get("who", b["who"]), "mood": s.get("mood", b["mood"])}
            if shot["look"] not in (*FRAMING, "duo") or shot["enter"] not in ENTER or shot["place"] not in PLACES:
                sys.exit(f'Unknown look, enter or place in a shot of: {b["say"]}')
            if shot["show"] == "keep":
                shot["show"] = old["show"]
            shots.append(shot)
    for a, b in zip(shots, shots[1:]):
        a["end"] = b["start"]
    shots[-1]["end"] = duration
    return shots


def runs(shots, get):
    """Merges the same thing in neighbouring shots into one, so it doesn't start again at each cut."""
    out = []
    for i, s in enumerate(shots):
        for item in get(s):
            for r in out:
                if r["item"] == item and r["last"] == i - 1:
                    r.update(end=s["end"], last=i)
                    if s["beat"] is not r["beats"][-1]:
                        r["beats"].append(s["beat"])
                    break
            else:
                out.append({"item": item, "start": s["start"], "end": s["end"], "last": i, "beat": s["beat"], "beats": [s["beat"]]})
    return out


# ---------- places, drawn here so there is nothing to license ----------

def shop():
    stripes = "".join(f'<path d="M{x} 560h120v150a60 60 0 0 1-120 0z" fill="{"#d8343f" if i % 2 else "#fff6e4"}"/>' for i, x in enumerate(range(360, 1800, 120)))
    lamps = "".join(f'<circle cx="{x}" cy="{y}" r="17" fill="#ffd976"/><circle cx="{x}" cy="{y}" r="40" fill="#ffd976" opacity=".25"/>'
                    for x, y in ((420, 420), (640, 452), (860, 468), (1080, 474), (1300, 468), (1520, 452), (1740, 420)))
    homes = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="1500" fill="#3b3f73"/>' + "".join(
        f'<rect x="{x + 40 + 90 * (k % 3)}" y="{y + 60 + 130 * (k // 3)}" width="46" height="64" fill="{"#ffd98a" if k % 4 else "#565b96"}"/>' for k in range(24))
        for x, y, w in ((0, 330, 330), (1830, 260, 330)))
    return f'''<svg viewBox="0 0 2160 2320"><defs><linearGradient id="dusk" x2="0" y2="1"><stop stop-color="#4a4a8f"/><stop offset=".6" stop-color="#f08a7b"/></linearGradient></defs>
<rect width="2160" height="2320" fill="url(#dusk)"/>{homes}<rect x="330" y="300" width="1500" height="1500" fill="#f4d9a8"/><rect x="330" y="300" width="1500" height="26" fill="#a8693a"/>
<path d="M330 410Q1080 540 1830 410" fill="none" stroke="#4d3a2c" stroke-width="7"/>{lamps}
<rect x="400" y="700" width="820" height="760" rx="16" fill="#8fd3dc" stroke="#7a4a28" stroke-width="22"/><path d="M460 1420L760 730h130L590 1420z" fill="#fff" opacity=".35"/>
<rect x="1310" y="700" width="420" height="1100" rx="12" fill="#a8693a" stroke="#7a4a28" stroke-width="22"/><rect x="1370" y="780" width="300" height="480" rx="10" fill="#8fd3dc"/><circle cx="1675" cy="1370" r="22" fill="#ffd976"/>
{stripes}<rect y="1790" width="2160" height="540" fill="#8a7f96"/><path d="M0 1790h2160M0 1910h2160M0 2070h2160" stroke="#6f6580" stroke-width="9"/></svg>'''


def bedroom():
    stars = "".join(f'<circle cx="{(k * 197) % 620 + 720}" cy="{(k * 131) % 520 + 420}" r="{3 + k % 4}" fill="#fff"/>' for k in range(26))
    return f'''<svg viewBox="0 0 2160 2320"><rect width="2160" height="2320" fill="#343763"/><rect y="1650" width="2160" height="670" fill="#5a3f4c"/>
<rect x="680" y="380" width="800" height="720" rx="18" fill="#141a3d" stroke="#cdb6a0" stroke-width="28"/>{stars}<circle cx="1300" cy="560" r="78" fill="#ffeeb8"/>
<path d="M1080 380v720M680 740h800" stroke="#cdb6a0" stroke-width="16"/><path d="M640 340h170q-20 420-150 800h-60zM1520 340h-170q20 420 150 800h60z" fill="#8d5a86"/>
<circle cx="1660" cy="1240" r="420" fill="#ffd27a" opacity=".16"/><circle cx="1660" cy="1240" r="240" fill="#ffd27a" opacity=".2"/><path d="M1560 1260h200l-46-130h-108z" fill="#ffd27a"/>
<path d="M1660 1260v220" stroke="#d9cbb8" stroke-width="16"/><rect x="1470" y="1480" width="420" height="34" fill="#9a6b45"/>
<rect x="600" y="1230" width="250" height="22" fill="#9a6b45"/><g><rect x="615" y="1110" width="34" height="120" fill="#e46a6a"/><rect x="655" y="1090" width="40" height="140" fill="#5fb3a5"/><rect x="701" y="1120" width="30" height="110" fill="#f2b84b"/><rect x="737" y="1100" width="44" height="130" fill="#7f8fd0"/></g></svg>'''


def classroom():
    desks = "".join(f'<g transform="translate({x} {y})"><rect width="380" height="34" rx="8" fill="#d99a5b"/><rect x="30" y="34" width="22" height="230" fill="#8a94a8"/><rect x="328" y="34" width="22" height="230" fill="#8a94a8"/></g>'
                    for x, y in ((420, 1560), (890, 1560), (1360, 1560), (200, 1800), (1580, 1800)))
    return f'''<svg viewBox="0 0 2160 2320"><rect width="2160" height="2320" fill="#f6e7c8"/><rect y="1500" width="2160" height="820" fill="#c98d55"/>
<path d="M0 1640h2160M0 1800h2160M0 2000h2160" stroke="#b57a45" stroke-width="8"/><rect x="620" y="400" width="920" height="820" rx="14" fill="#2f6b57" stroke="#a8693a" stroke-width="30"/>
<rect x="640" y="1210" width="880" height="26" fill="#8a5630"/><rect x="760" y="1192" width="90" height="18" rx="6" fill="#fff"/><rect x="60" y="420" width="420" height="640" rx="10" fill="#a9ddf0" stroke="#fff" stroke-width="28"/>
<path d="M270 420v640M60 740h420" stroke="#fff" stroke-width="18"/><circle cx="1800" cy="560" r="110" fill="#fff" stroke="#5b4636" stroke-width="16"/><path d="M1800 560v-66M1800 560l46 30" stroke="#5b4636" stroke-width="12" stroke-linecap="round"/>{desks}</svg>'''


def tech():
    grid = "".join(f'<path d="M{x} 0V2320" /><path d="M0 {x}H2160"/>' for x in range(0, 2320, 120))
    racks = "".join(f'<g transform="translate({x} 1290)"><rect width="230" height="1030" rx="14" fill="#182447" stroke="#3d57a8" stroke-width="8"/>' + "".join(
        f'<rect x="24" y="{30 + 92 * k}" width="182" height="62" rx="8" fill="#22315f"/><circle cx="52" cy="{61 + 92 * k}" r="9" fill="{("#5ef2b0", "#ffd65c", "#5ec8f2")[(k + x) % 3]}"/><path d="M84 {61 + 92 * k}h96" stroke="#3d57a8" stroke-width="8"/>' for k in range(10)) + "</g>"
        for x in (560, 800, 1130, 1370))
    return f'''<svg viewBox="0 0 2160 2320"><defs><radialGradient id="dusk" cx=".5" cy=".35" r=".7"><stop stop-color="#2b3f86"/><stop offset="1" stop-color="#101736"/></radialGradient></defs>
<rect width="2160" height="2320" fill="url(#dusk)"/><g stroke="#4c69c9" stroke-width="3" opacity=".28">{grid}</g>{racks}</svg>'''


def doodles():
    d = lambda x, y, s, r: f'<g transform="translate({x} {y}) rotate({r})">{s}</g>'
    coin = '<circle r="58" fill="#f2b84b" stroke="#1c2740" stroke-width="8"/><text y="24" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="70" fill="#1c2740">$</text>'
    star = '<path d="M0-60 17-20 60-16 27 12 37 54 0 31-37 54-27 12-60-16-17-20z" fill="#ffd65c" stroke="#1c2740" stroke-width="8" stroke-linejoin="round"/>'
    note = '<rect x="-90" y="-48" width="180" height="96" rx="12" fill="#9fd8b4" stroke="#1c2740" stroke-width="8"/><circle r="26" fill="none" stroke="#1c2740" stroke-width="8"/>'
    return "<svg viewBox='0 0 2160 2320'>" + d(610, 330, coin, -14) + d(1560, 380, star, 12) + d(1500, 1270, note, 16) + d(640, 1290, star, -18) + d(1590, 1720, coin, 10) + d(560, 1800, note, -14) + "</svg>"


PLACES = {"shop": lambda: ("", shop()), "bedroom": lambda: ("", bedroom()), "paper": lambda: ("paper", doodles()), "classroom": lambda: ("", classroom()), "tech": lambda: ("", tech()),
          "burst": lambda: ("burst", '<i class="spin"></i>')}


# ---------- things on screen ----------

def money(n, sign="$"):
    digits = f"{n:.0f}"
    if sign == "₹" and len(digits) > 3:  # Indian grouping: 12,34,567
        return sign + re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", digits[:-3]) + "," + digits[-3:]
    return f"{sign}{n:,.0f}"


def fit(text, size, width=830):
    """The biggest size up to `size` that keeps the text on one line."""
    return min(size, int(width / len(text) / .62))


def split_lines(lines):
    """One long line becomes two of about the same length, so it stays big."""
    if len(lines) > 1 or len(lines[0]) < 17:
        return lines
    words = lines[0].split()
    cut = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
    return [" ".join(words[:cut]), " ".join(words[cut:])]


def rich(text, esc):
    return re.sub(r"\*\*(.+?)\*\*", r"<mark>\1</mark>", esc(text))


def thing(p, n, r, kit, figures, sounds):
    """Returns (html, js) for one thing. r has when it comes and goes; sounds collects (time, name)."""
    esc, key = kit.esc, kit.key
    kind, me, t, js = p["type"], f"#prop-{n}", r["start"], []
    said = lambda word, fallback: round(find_word(r["beat"], word, t - 9, key), 3) if word else round(t + fallback, 3)
    if kind == "headline":
        body = '<div class="mid">' + "".join(f'<span class="out" style="font-size:{fit(x + "x" * (sum(map(x.count, "MW")) // 2), 124 if i else 84)}px">{esc(x)}</span>' for i, x in enumerate(split_lines(p["lines"]))) + "</div>"
        if t > 0:  # At 0 it is already there: the first frame is the thumbnail.
            js.append(f'popin("{me} .mid",{t});')
    elif kind == "ticket":
        balls = "".join(f"<i>{esc(x)}</i>" for x in p["numbers"])
        body = f'<div class="mid"><div class="panel ticket"><h3>{esc(p["title"])}</h3><div class="balls">{balls}</div><strong>{esc(p["value"])}</strong><small>{esc(p["small"])}</small></div></div>'
        js.append(f'drop("{me} .ticket",{t},-3);')
        sounds.append((t, "whoosh"))
        if p.get("mark"):
            js.append(f'tl.set("{me} small",{{backgroundColor:"#ffe45c"}},{said(p["mark"], .5)});')
    elif kind == "stamp":
        at = said(p.get("at"), .1)
        body = f'<div class="mid"><div>{"<br>".join(esc(x) for x in p["lines"])}</div></div>'
        js += [f'tl.set("{me} .mid div",{{opacity:0}},{t});', f'slam("{me} .mid div",{at},-8);', f"shake({at + .15:.3f});"]
        sounds.append((at + .13, "thud"))
    elif kind == "calendar":
        body = f'<div class="mid"><div class="panel calendar"><h3>{esc(p["title"])}</h3>' + "".join(f'<div class="n" data-n="{i}">{i}</div>' for i in range(1, p["to"] + 1)) + "</div></div>"
        js.append(f'popin("{me} .calendar",{t});')
        span = min(1.3, r["end"] - t - .45)
        for i in range(1, p["to"] + 1):
            at = t + span * (i - 1) / (p["to"] - 1)
            js.append(f'flip("{me} .n",{i},{at:.3f});')
            if i % 2 == 0:
                sounds.append((at, "tick"))
    elif kind == "sum":
        body = '<div class="mid"><div class="panel sum">' + "".join(f'<div class="s{i}" style="font-size:{fit(x, 112, 690)}px">{esc(x)}</div>' for i, x in enumerate(p["lines"])) + "</div></div>"
        js.append(f'popin("{me} .sum",{t});')
        step = min(.42, (r["end"] - t - .5) / len(p["lines"]))
        for i in range(1, len(p["lines"])):
            js.append(f'later("{me} .s{i}",{t},{t + i * step:.3f});')
            sounds.append((t + i * step, "pop"))
    elif kind == "coins":  # Two coins; the second one grows or shrinks from the size of the first.
        a, b = p["left"], p["right"]
        body = '<div class="mid coins">' + "".join(f'<figure class="c{i}"><div class="coin">{esc(c["value"])}</div><figcaption class="out">{esc(c["label"])}</figcaption></figure>' for i, c in enumerate((a, b))) + "</div>"
        at = said(p.get("at"), .5)
        js += [f'popin("{me} .c0",{t});', f'popin("{me} .c1",{t + .12:.3f});', f'tl.set("{me} .coin",{{scale:{p.get("first", 1)}}},{t});',
               f'tl.to("{me} .c1 .coin",{{scale:{p["scale"]},duration:.55,ease:"back.inOut(1.6)"}},{at});']
        sounds += [(t, "pop"), (at + .2, "coin")]
    elif kind == "quiz":
        opts = "".join(f'<div class="opt o{i}"><b>{"ABC"[i]}</b><span>{esc(x)}</span></div>' for i, x in enumerate(p["options"]))
        body = f'<div class="mid"><div class="panel quiz"><h3>{esc(p["question"])}</h3>{opts}<div class="time"><i></i></div></div></div>'
        js.append(f'popin("{me} .quiz",{t});')
        for i in range(len(p["options"])):
            js.append(f'later("{me} .o{i}",{t},{t + .15 + .13 * i:.3f});')
            sounds.append((t + .15 + .13 * i, "pop"))
        r["quiz"] = True
    elif kind == "bars":
        v, top = p["values"], max(p["values"])
        body = (f'<div class="mid"><div class="panel bars"><h3 style="font-size:{fit(p["title"], 54, 740)}px">{esc(p["title"])}</h3><div class="row">{"<i></i>" * len(v)}</div>'
                f'<p class="a">{esc(p["first"])}</p><p class="b">{esc(p["last"])}</p></div></div>')
        js.append(f'popin("{me} .bars",{t});')
        for i, x in enumerate(v):
            at = t + .4 + i * .055
            js.append(f'tl.fromTo("{me} .row i:nth-child({i + 1})",{{scaleY:0}},{{scaleY:{x / top:.4f},duration:.34,ease:"power3.out"}},{at:.3f});')
            if i % 2:
                sounds.append((at, "tick"))
    elif kind == "count":
        at, steps, sign = said(p.get("at"), .3), 26, p.get("sign", "$")
        span = min(1.5, r["end"] - at - .6)
        eased = [1 - (1 - i / steps) ** 3 for i in range(steps + 1)]
        nums = [p["from"] + (p["to"] - p["from"]) * e for e in eased]
        body = (f'<div class="mid"><div class="countlabel out">{esc(p["label"])}</div><div class="count">'
                + "".join(f'<span class="out" data-n="{i}">{money(x, sign)}</span>' for i, x in enumerate(nums)) + "</div></div>")
        js.append(f'flip("{me} .count span",0,{t});')
        for i in range(1, steps + 1):
            js.append(f'flip("{me} .count span",{i},{at + span * i / steps:.3f});')
            if i % 3 == 0:
                sounds.append((at + span * i / steps, "tick"))
        js += [f'tl.set("{me} .count span",{{color:"#ffd65c"}},{at + span:.3f});', f'from("{me} .count",{{scale:1.22}},{{scale:1,duration:.4,ease:"back.out(2)"}},{at + span:.3f});']
        sounds.append((at + span, "ding"))
    elif kind == "sticker":
        body = f'<div class="mid"><div style="font-size:{min(fit(x, 78, 860) for x in p["lines"])}px">{"<br>".join(esc(x) for x in p["lines"])}</div></div>'
        js.append(f'slam("{me} .mid div",{t},-4);')
        sounds.append((t + .1, "pop"))
    elif kind == "title":
        words = p["text"].replace("**", "").split()
        size = min(150, fit(max(words, key=len), 150), int((640 * 830 / len(" ".join(words)) / .95) ** .5))
        body = f'<div class="mid"><div class="out big-title" style="font-size:{size}px">{rich(p["text"], esc)}</div>' + (f'<div class="out big-sub">{rich(p["sub"], esc)}</div>' if p.get("sub") else "") + "</div>"
        js.append(f'popin("{me} .mid",{t});')
        sounds.append((t, "pop"))
    elif kind in CARDS:
        inner, texts = kit.card_html(p, figures)
        body = f'<div class="mid"><div class="panel card k-{kind}"><div class="in">{inner}</div></div></div>'
        js.append(f'popin("{me} .card",{t});')
        sounds.append((t, "pop"))
        # Timed over every shot this card is in, so an item already seen stays, and one not reached yet waits.
        first, last, beats = r["whole"]
        words = [{**w, "start": w["start"] + b["voice"] - first} for b in beats for w in b["words"] if b["voice"] + w["start"] >= first - .1]
        times = kit.reveal_times(texts, words, first, last - first)
        if times and "<h1" not in inner and "<h2" not in inner:
            times[0] = min(times[0], round(first + .5, 3))
        for k, at in enumerate(times):
            if at >= r["end"]:
                js.append(f'tl.set("{me} [data-r=\\"{k}\\"]",{{opacity:0}},{t});')
            elif at > t:
                js.append(f'later("{me} [data-r=\\"{k}\\"]",{t},{at:.3f});')
                if at > t + .4:
                    sounds.append((at, "pop"))
    else:
        sys.exit(f"Unknown thing in a shot: {kind}")
    front = " front" if kind in FRONT else ""
    return (f'<div id="prop-{n}" class="clip prop {kind if kind in ("headline", "stamp", "sticker") else ""}{front}" data-start="{t:.3f}" data-duration="{r["end"] - t:.3f}" '
            f'data-track-index="{2 + n % 2}">{body}</div>', js)


# ---------- sound effects ----------

def effect(name, rate):
    t = np.arange(int(rate * {"whoosh": .32, "thud": .4, "tick": .04, "ding": .9, "coin": .35, "pop": .14}[name])) / rate
    if name == "whoosh":
        noise = np.random.default_rng(4).standard_normal(len(t))
        smooth = np.convolve(noise, np.ones(9) / 9, "same")
        return .28 * smooth * np.sin(np.pi * t / t[-1]) ** 2
    if name == "thud":
        return .95 * np.sin(2 * np.pi * (55 * t + 9 * (1 - np.exp(-18 * t)))) * np.exp(-9 * t)
    if name == "tick":
        return .28 * np.sin(2 * np.pi * 1900 * t) * np.exp(-140 * t)
    if name == "ding":
        return .4 * (np.sin(2 * np.pi * 1320 * t) + .5 * np.sin(2 * np.pi * 1980 * t)) * np.exp(-5 * t)
    if name == "coin":
        return .35 * np.where(t < .07, np.sin(2 * np.pi * 988 * t), np.sin(2 * np.pi * 1319 * t)) * np.exp(-8 * t)
    return .5 * np.sin(2 * np.pi * (520 * t + 1800 * t ** 2)) * np.exp(-30 * t) * np.minimum(1, t / .003)


# ---------- hosts ----------

def host_js(rig, shots, flap):
    js, seen = [], False
    for s in shots:
        t, end, b = s["start"], s["end"], s["beat"]
        here = s["look"] == "duo" or s["look"] != "none" and s["who"] == rig
        if not here:
            if seen:
                js.append(f'hide("{rig}",{t});')
            seen = False
            continue
        cx, by, size, tilt = DUO[rig] if s["look"] == "duo" else FRAMING[s["look"]][:4]
        js.append(f'place("{rig}",{cx - 470},{by - 1074},{size},{s.get("tilt", tilt)},{t});')
        js.append(f'{"rise" if s["look"] == "peek" else "hop"}("{rig}",{t});')
        seen = True
        talking = b["who"] == rig
        mood = s["mood"] if talking or s["who"] == rig else s.get("other", "idle")
        base = "happy-1" if mood == "happy" else "idle-1"
        js.append(f'pose("{rig}","{mood + "-1" if mood in MOODS else base}",{t});')
        talk = t if mood not in MOODS else t + 1.4 if talking and end - t > 2.2 else end
        if talk < end and talk > t:
            js += [f'pose("{rig}","{base}",{talk:.3f});', f'hop("{rig}",{talk:.3f});']
        if talk < end - 1.5:
            js += [f'pose("{rig}","idle-2",{talk + 1.1:.3f});', f'pose("{rig}","{base}",{talk + 1.21:.3f});']
        if not (flap and talking and talk < end):
            continue
        opening, step = "happy-1" if base == "idle-1" else "idle-1", 1 / b["mouth_fps"]
        patch, last = f"{rig}-mouth-{opening}", None
        for k, is_open in enumerate(b["mouth"]):
            at = b["voice"] + k * step
            if at < talk or at >= min(end, b["voice_end"]):
                continue
            on = int(is_open) if base == "idle-1" else 1 - int(is_open)
            if on != last:
                js.append(f'lip("{patch}",{on},{at:.3f});')
                last = on
        js.append(f'lip("{patch}",0,{min(end - .001, max(talk, b["voice_end"])):.3f});')
    return js


# ---------- the reel ----------

def write(kit, work, out, beats, duration, places, rigs, flaps, fill):
    """kit is build.py itself, for the helpers both styles share."""
    esc, key, rate = kit.esc, kit.key, kit.RATE
    shots, sounds, js, clips, figures = shots_of(beats, duration, key, places), [], [], [], []
    for i, s in enumerate(shots):
        if i:
            js.append(f'enter("{s["enter"]}",{s["start"]});')
            if s["enter"] in ("whip", "zoom"):
                sounds.append((s["start"] - .16, "whoosh"))
        out_time = {"whip": .12, "zoom": .14}.get(shots[i + 1]["enter"], 0) if i + 1 < len(shots) else 0
        if s.get("move"):
            wait = .25 if i and s["enter"] != "cut" else 0
            a, b = {"push": (1, 1.16), "pull": (1.14, 1)}[s["move"]]
            js.append(f'drift({a},{b},{s["start"] + wait:.3f},{s["end"] - s["start"] - wait - out_time - .01:.3f});')
    grounds = []
    for n, r in enumerate(runs(shots, lambda s: [s["place"]])):
        cls, body = PLACES[r["item"]]()
        body = re.sub(r"\bdusk\b", f"dusk{n}", body)
        grounds.append(f'<div id="place-{n}" class="clip place {cls}" data-layout-ignore data-start="{r["start"]:.3f}" data-duration="{r["end"] - r["start"]:.3f}" data-track-index="0">{body}</div>')
        if r["item"] == "burst":
            js.append(f'tl.fromTo("#place-{n} .spin",{{rotation:0}},{{rotation:{14 * (r["end"] - r["start"]):.1f},duration:{r["end"] - r["start"]:.3f},ease:"none"}},{r["start"]});')
    things = runs(shots, lambda s: s["show"])
    for n, r in enumerate(things):
        same = [x for x in things if x["item"] == r["item"]]
        r["whole"] = same[0]["start"], same[-1]["end"], [b for b in beats if any(b is y for x in same for y in x["beats"])]
        body, more = thing(r["item"], n, r, kit, figures, sounds)
        clips.append(body)
        js += more
        if r.get("quiz"):
            p = r["item"]
            hold = next(s["beat"] for s in shots if p in s["show"])
            a, b = r["start"] + .6, hold["end"]
            js.append(f'tl.fromTo("#prop-{n} .time i",{{scaleX:1}},{{scaleX:0,duration:{b - a:.3f},ease:"none"}},{a:.3f});')
            sounds += [(a + k * .5, "tick") for k in range(int((b - a) / .5) + 1)]
            shown = next((s["start"] for s in shots if p in s["show"] and s.get("reveal")), None)
            if shown:
                for i in range(len(p["options"])):
                    js.append(f'tl.set("#prop-{n} .o{i}",{{{"backgroundColor:\"#bff0cd\"" if i == p["answer"] else "opacity:.28"}}},{shown});')
                js.append(f'from("#prop-{n} .o{p["answer"]}",{{scale:1.14}},{{scale:1,duration:.45,ease:"back.out(2.4)"}},{shown});')
                sounds.append((shown, "ding"))
    for f in figures:
        shutil.copy(work / f, out / "assets" / pathlib.Path(f).name)
    for rig in rigs:
        js += host_js(rig, shots, flaps[rig])

    # Captions: up to 3 words, never carried over a cut.
    caps, cap_js, n = [], [], 0
    cuts = [s["start"] for s in shots] + [duration + 9]
    for b in beats:
        group, keys = [], {key(w) for w in b.get("keys", [])}
        for j, w in enumerate(b["words"]):
            group.append(w)
            nxt = b["words"][j + 1] if j + 1 < len(b["words"]) else None
            t0 = b["voice"] + group[0]["start"]
            cut = min(c for c in cuts if c > t0 + .02)
            chars = sum(len(x["text"]) + 1 for x in group)
            if not (nxt is None or len(group) == 3 or chars + len(nxt["text"]) > 15 or re.search(r"[.!?,:;]$", w["text"]) or b["voice"] + nxt["start"] >= cut - .02):
                continue
            t1 = b["voice"] + (nxt["start"] if nxt and nxt["start"] - w["end"] < .5 else w["end"] + .25)
            t1 = min(max(t1, t0 + .12), b["end"])
            shot = [s for s in shots if s["start"] <= t0 + .06][-1]
            y = shot.get("caption") or (1080 if shot["look"] == "duo" else FRAMING[shot["look"]][4])
            words = " ".join(f'<b>{esc(x["text"])}</b>' if re.search(r"\d", x["text"]) or key(x["text"]) in keys else f'<span>{esc(x["text"])}</span>' for x in group)
            size = min(112, int(800 / max(1, chars - 1) / .60))
            caps.append(f'<div id="cap-{n}" class="clip cap" style="top:{y}px;font-size:{size}px" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="0"><div>{words}</div></div>')
            cap_js.append(f'pop("#cap-{n} > div",{t0:.3f});')
            if shot["look"] != "none":
                js.append(f'nod("{b["who"]}",{t0 + .001:.3f});') if t0 - shot["start"] > .28 else None
            n, group = n + 1, []

    track = np.zeros(int(duration * rate) + 1, np.float32)
    for at, name in sounds:
        x, i = effect(name, rate), max(0, int(at * rate))
        x = x[:max(0, len(track) - i)]
        track[i:i + len(x)] += x
    kit.write_wav(out / "assets/effects.wav", track)

    fill = {**fill, "PLACES": "\n".join(grounds), "PROPS": "\n".join(clips), "HOSTS": "".join(f'<div id="{r}-at" class="at" data-layout-ignore>{h}</div>' for r, h in rigs.items()),
            "JS": "\n".join(js), "CAPS": "\n".join(caps), "CAP_JS": "\n".join(cap_js), "KEY": "#ffd65c"}
    for name in ("index.html", "compositions/stage.html", "compositions/captions.html"):
        text = (ROOT / "template/scenes" / pathlib.Path(name).name).read_text()
        (out / name).write_text(re.sub(r"\{\{(\w+)\}\}", lambda x: fill[x[1]], text))
    return len(shots)
