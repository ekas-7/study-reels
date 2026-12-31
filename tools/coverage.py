"""Checks that every source unit is taught in some reel. Exits 1 unless coverage is 100%.

usage: coverage.py work/notes            check script.json against the PDF units
       coverage.py work/notes --final    also check the rendered reels, by listening to them with whisper

A unit passes when a beat claims it in "covers" AND that beat (speech + screen) really contains
all its numbers and acronyms and at least 70% of its key words. Claiming alone is not enough.
"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

NEED = 0.7
STOP = set("""a an the and or but if then than that this these those there here is are was were be been being am do does did done
to of in on at by for from with without into onto over under as it its they them their he she his her we our you your i my me not no
so such can could will would shall should may might must have has had also very just more most much many some any each every all both
few other another same own only which who whom whose what when where why how about between during before after above below up down out
off again further once because while until e.g i.e etc via per use used uses using make makes made get gets called known means mean
one thing things way example""".split())
NUM = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
SYMBOLS = {"→": " to ", "=": " equals ", "%": " percent ", "×": " times ", "≥": " at least ", "≤": " at most ", "&": " and "}


def norm(text):
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)
    for a, b in SYMBOLS.items():
        text = text.replace(a, b)
    return text.replace("’", "'")


def stem(w):
    w = NUM.get(w, w)
    for end in ("ations", "ation", "ingly", "ings", "ing", "ies", "ied", "ers", "ed", "es", "er", "ly", "s", "e", "y"):
        if w.endswith(end) and len(w) - len(end) >= 3:
            w = w[:-len(end)]
            break
    return w[:-1] if len(w) > 3 and w[-1] == w[-2] else w


def tokens(text):
    return re.findall(r"[^\W_]+(?:[.'][^\W_]+)*", norm(text))


def bag(text):
    out = set()
    for t in tokens(text):
        t = t.lower().removesuffix("'s")
        out |= {t, stem(t)}
        out |= {stem(p) for p in re.split(r"[.']", t) if p}
    return out


def needed(text):
    """(strict, soft): strict must all appear, soft must mostly appear."""
    strict, soft = set(), set()
    for t in tokens(text):
        low = t.lower().removesuffix("'s")
        if re.search(r"\d", t) or (len(t) > 1 and t.isupper()):
            strict.add(low)
        elif low not in STOP and len(low) > 1:
            soft.add(low)
    return strict, soft


def flat(x):
    if isinstance(x, dict):
        return " ".join(flat(v) for k, v in x.items() if k not in ("type", "src"))
    if isinstance(x, list):
        return " ".join(map(flat, x))
    return str(x)


def screen(beat):
    """The words a beat puts on screen: its card, or the things its shots show."""
    out = [flat(beat.get("card", {}))]
    for shot in beat.get("shots", []):
        for thing in shot.get("show", []) if shot.get("show") != "keep" else []:
            # Leave out settings, which nobody sees: which word starts it, how big a coin is, the height of the bars.
            out.append(flat({k: v for k, v in thing.items() if k not in ("at", "mark", "scale", "answer") and not (thing["type"], k) in (("bars", "values"), ("coins", "first"))}))
    return " ".join(out)


def load_units(work):
    data = json.loads((work / "units.json").read_text())
    path = work / "visual.json"
    visual = json.loads(path.read_text()) if path.exists() else {}
    units, unread = [], []
    for u in data["units"]:
        if u.get("needs_reading"):
            found = visual.pop(u["id"], None)
            if found is None:
                unread.append(u)
                continue
            units += [{"id": f"{u['id']}.{i}", "page": u["page"], "kind": u["kind"], "text": t} for i, t in enumerate(found, 1)]
        else:
            units.append(u)
    lost = {str(p["page"]): p["lost_words"] for p in data["pages"] if p["lost_words"]}
    for key, found in visual.items():  # Extra lines the reader added by hand, keyed "page-N".
        n = key.removeprefix("page-")
        lost.pop(n, None)
        units += [{"id": f"{key}.{i}", "page": int(n), "kind": "text", "text": t} for i, t in enumerate(found, 1)]
    return data, units, unread, lost


def check(work):
    data, units, unread, lost = load_units(work)
    script = json.loads((work / "script.json").read_text())
    claims, known, errors = {}, {u["id"] for u in units}, []
    for reel in script["reels"]:
        for i, beat in enumerate(reel["beats"], 1):
            for uid in beat.get("covers", []):
                if uid not in known:
                    errors.append(f"reel {reel['id']} beat {i} claims unknown unit {uid}")
                claims.setdefault(uid, []).append((reel["id"], i, beat["say"] + " " + screen(beat)))
    rows = []
    for u in units:
        got = claims.get(u["id"], [])
        have = bag(" ".join(c[2] for c in got))
        strict, soft = needed(u["text"])
        miss_strict = sorted(w for w in strict if w not in have and stem(w) not in have)
        miss_soft = sorted(w for w in soft if w not in have and stem(w) not in have)
        score = 1 - len(miss_soft) / len(soft) if soft else 1
        state = "missing" if not got else "thin" if miss_strict or score < NEED else "covered"
        rows.append({**u, "state": state, "where": [f"{r}.{b}" for r, b, _ in got],
                     "absent": miss_strict + miss_soft if state == "thin" else miss_soft})
    for u in unread:
        errors.append(f"{u['id']} has not been read by eye yet: {u['image']} (add it to visual.json, [] if purely decorative)")
    for n, w in lost.items():
        errors.append(f"page {n} has words extraction missed: {' '.join(w[:20])} (add them to visual.json as \"page-{n}\")")
    return data, script, rows, errors


def listen(work, script):
    """Transcribe each finished reel and compare with its script."""
    name, results = work.name, []
    look = lambda b: (b.get("card", {}), b.get("shots", []), b.get("who", "lead"))
    whisper = shutil.which("whisper-cli")
    model = pathlib.Path.home() / ".cache/hyperframes/whisper/models/ggml-small.en.bin"

    def one(reel):
        path = pathlib.Path("output") / name / f"reel-{reel['id']}.mp4"
        if not path.exists():
            return reel["id"], None, f"{path} does not exist"
        built = json.loads((work / "reels" / reel["id"] / "timeline.json").read_text())
        spoken_now = [b["say"] for b in reel["beats"]]
        if [b["say"] for b in built["beats"]] != spoken_now or [look(b) for b in built["beats"]] != [look(b) for b in reel["beats"]]:
            return reel["id"], None, "was rendered from an older script: build and render it again"
        if path.stat().st_mtime < (work / "reels" / reel["id"] / "timeline.json").stat().st_mtime:
            return reel["id"], None, "is older than its build: render it again"
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))
        if abs(dur - built["duration"]) > .25:
            return reel["id"], None, f"lasts {dur:.1f}s, expected {built['duration']:.1f}s"
        if not (whisper and model.exists()):
            return reel["id"], None, "could not be listened to: whisper-cli or its small.en model is missing"
        with tempfile.TemporaryDirectory() as tmp:
            wav = os.path.join(tmp, "a.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", "16000", "-ac", "1", wav], check=True)
            text = subprocess.run([whisper, "-m", model, "-f", wav, "-np", "-t", "4"], capture_output=True, text=True).stdout
            text = re.sub(r"\[[\d:.]+ --> [\d:.]+\]", " ", text)  # Its no-timestamps mode skips speech in long files.
        want = [w for w in tokens(" ".join(spoken_now)) if w.lower() not in STOP and len(w) > 2]
        have = bag(text)
        missed = [w for w in want if w.lower() not in have and stem(w.lower()) not in have]
        heard = 1 - len(missed) / max(1, len(want))
        return reel["id"], heard, "" if heard >= .8 else "speech does not match the script, listen to it: " + " ".join(missed[:15])

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(one, script["reels"]))
    return results


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    work = pathlib.Path(sys.argv[1])
    data, script, rows, errors = check(work)
    good = sum(r["state"] == "covered" for r in rows)
    total = len(rows)
    pct = 100 * good / total if total else 0
    part = f" of {data['part']}, not the whole PDF," if data.get("part") else ""
    lines = [f"# Coverage: {pathlib.Path(data['source']).name}", "",
             f"**{good} of {total} source units covered ({pct:.1f}%)**{part} across {len(script['reels'])} reels.", ""]
    bad = [r for r in rows if r["state"] != "covered"]
    for r in bad:
        why = "no beat claims it" if r["state"] == "missing" else f"beat {', '.join(r['where'])} leaves out: {', '.join(r['absent'])}"
        lines.append(f"- NOT COVERED `{r['id']}` {why}. Source: {r['text']}")
    lines += [f"- PROBLEM {e}" for e in errors]
    if "--final" in sys.argv:
        lines += ["", "## Finished reels", ""]
        for rid, heard, problem in listen(work, script):
            lines.append(f"- reel {rid}: " + (f"PROBLEM {problem}" if problem else f"matches its script, {heard:.0%} of key words recognised by ear"))
            if problem:
                errors.append(f"reel {rid} {problem}")
    print("\n".join(lines[2:]))
    skipped = [f"page {p['page']}: {t}" for p in data["pages"] for t in p["furniture"]]
    lines += ["", "## Where each unit is taught", "", "| Unit | Page | Reel.beat | Source text |", "| --- | --- | --- | --- |"]
    lines += [f"| {r['id']} | {r['page']} | {', '.join(r['where']) or 'none'} | {r['text'].replace('|', '/')} |" for r in rows]
    by_eye = [f"page {p['page']}: {t}" for p in data["pages"] for t in p.get("axis", []) + p.get("formulas", [])]
    if by_eye:
        lines += ["", "## Chart axes and formulas, checked through their figure", ""] + [f"- {s}" for s in by_eye]
    if skipped:
        lines += ["", "## Left out as headers, footers or page numbers", ""] + [f"- {s}" for s in skipped]
    out = pathlib.Path("output") / work.name
    out.mkdir(parents=True, exist_ok=True)
    (out / "coverage.md").write_text("\n".join(lines) + "\n")
    print(f"\nFull table: {out / 'coverage.md'}")
    sys.exit(1 if bad or errors or not total else 0)


if __name__ == "__main__":
    main()
