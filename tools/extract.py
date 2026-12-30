"""PDF -> numbered source units. Every word on every page ends up in a unit or in the visible 'furniture' list.

usage: extract.py input/notes.pdf work/notes [10-11]    the last part limits it to some pages
writes units.json, units.md (to read), pages/pNN.png, figures/*.png
"""
import collections, json, pathlib, re, sys
import pymupdf as fitz

BULLET = re.compile(r"^\s*(?:[^\w\s\"'“‘(\[$€£+=<>≈~#√∑∫]|o(?=\s)|\(?\d{1,2}[.)]|\(?[a-zA-Z][.)])\s+")
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])")
ABBREV = re.compile(r"\b(?:e\.g|i\.e|etc|vs|Dr|Mr|Ms|Mrs|Fig|Eq|No|approx|cf)\.$", re.I)


def sentences(text):
    out = []
    for part in SENTENCE.split(text):
        if out and ABBREV.search(out[-1]):
            out[-1] += " " + part
        else:
            out.append(part)
    return [s.strip() for s in out if s.strip()]


def squash(text):
    return re.sub(r"\d+", "#", re.sub(r"\s+", " ", text)).strip().lower()


def text_lines(page):
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            yield fitz.Rect(line["bbox"]), "".join(s["text"] for s in line["spans"]).strip()


def spot(rect):
    """Rough position, so the same line on another page is recognised even if it moved by a point."""
    return round((rect.y0 + rect.y1) / 16)


def find_furniture(doc):
    """Running headers, footers and page numbers: near the top or bottom edge, and in the same place on most pages."""
    seen = collections.defaultdict(set)
    for n, page in enumerate(doc):
        h = page.rect.height
        for r, text in text_lines(page):
            if text and (r.y1 < h * .15 or r.y0 > h * .88):
                for near in (-1, 0, 1):
                    seen[squash(text), spot(r) + near].add(n)
    need = max(2, round(len(doc) * .6))
    return {k for k, pages in seen.items() if len(pages) >= need}


def is_furniture(rect, text, page, furniture):
    h = page.rect.height
    if not (rect.y1 < h * .15 or rect.y0 > h * .88):
        return False
    outer = rect.y1 < h * .08 or rect.y0 > h * .92
    return (squash(text), spot(rect)) in furniture or bool(outer and re.fullmatch(r"(page )?#( ?(/|of) ?#)?", squash(text)))


def merge(rects, gap=2, side=None):
    """Join rectangles that touch: one picture is often stored as many thin strips."""
    rects = [fitz.Rect(r) for r in rects]
    i = 0
    while i < len(rects):
        grown = rects[i] + (-(side or gap), -gap, side or gap, gap)
        hit = next((j for j in range(len(rects)) if j != i and grown.intersects(rects[j])), None)
        if hit is None:
            i += 1
        else:
            rects[i] |= rects[hit]
            del rects[hit]
            i = 0
    return rects


MATH = re.compile(r"(^|\+)l?cm(mi|sy|ex|ss|r|bx)|(^|\+)(msam|msbm)|math", re.I)
SYMBOL = re.compile(r"(^|\+)(cm(mi|sy|ex)|msam|msbm)|math", re.I)


def formulas(page, latex):
    """Formulas set in maths fonts lose their powers, fractions and brackets as plain text, so they are read by eye.
    In a document set entirely in LaTeX fonts, only those with tall brackets, sums or integrals can be told apart."""
    lines = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            fonts = [s["font"] for s in line["spans"] if s["text"].strip()]
            lines.append((fitz.Rect(line["bbox"]), fonts))
    if latex:
        return merge([r for r, fonts in lines if any(re.search("cmex", f, re.I) for f in fonts)], 6)
    groups = merge([r for r, fonts in lines if fonts and all(MATH.search(f) for f in fonts)], 14, 60)
    return [g for g in groups if any(g.intersects(r) and any(SYMBOL.search(f) for f in fonts) for r, fonts in lines)]


def repeated_pictures(doc):
    """Logos and backgrounds: the same picture in the same place on most pages."""
    seen = collections.Counter()
    for page in doc:
        seen.update({(i["digest"], tuple(round(v / 4) for v in i["bbox"])) for i in page.get_image_info(hashes=True)})
    return {k for k, c in seen.items() if c >= max(3, round(len(doc) * .6))}


def paragraphs(page, skip, furniture, dropped, body, charts, maths, ticks):
    """Text lines grouped into headings, bullets and paragraphs, in reading order."""
    marked, done, cur, last = False, [], None, None
    for block in page.get_text("dict", sort=True)["blocks"]:
        if block["type"] != 0:
            continue
        fresh = True
        for line in block["lines"]:
            rect = fitz.Rect(line["bbox"])
            mid = (rect.tl + rect.br) / 2
            text = "".join(s["text"] for s in line["spans"]).strip()
            if not text or any(mid in t for t in skip):
                continue
            if is_furniture(rect, text, page, furniture):
                dropped.append(text)
                continue
            if any(text == t and abs(rect.x0 - r.x0) < 3 and abs(rect.y0 - r.y0) < 3 for r, t in done):
                ticks.append((text, "shadow"))  # The same words printed twice for a shadow effect.
                continue
            done.append((rect, text))
            if any(mid in m for m in maths):
                ticks.append((text, "formula"))
                continue
            if any(mid in c for c in charts) and re.fullmatch(r"[\s\d.,$€£%+−–-]+|((19|20)\d\d\s*)+|([A-Z][a-z]{2}-\d\d\s*)+[\d.]*", text):
                ticks.append((text, "axis"))  # Axis numbers mean nothing alone: the chart itself must be read by eye.
                continue
            if not re.search(r"\w", text):  # A bullet symbol on its own line: the next line is the item.
                marked = True
                continue
            size = max(s["size"] for s in line["spans"])
            bold = all(s["flags"] & 16 or "bold" in s["font"].lower() for s in line["spans"] if s["text"].strip())
            heading = len(text) < 90 and (size > body * 1.18 or (bold and not text.endswith((".", ","))))
            kind = "bullet" if marked or BULLET.match(text) else "heading" if heading else "text"
            marked = False
            # A wrapped line continues its paragraph, even when the PDF stores every line as its own block.
            wraps = cur and kind == "text" and cur["kind"] != "heading" and abs(size - cur["size"]) < .5 and \
                -size < rect.y0 - last.y1 < size * .45 and rect.x0 > cur["x"] - size * .3
            if fresh and cur and not wraps:
                yield cur
                cur = None
            fresh, last = False, rect
            joins = cur and (kind == cur["kind"] == "heading" and abs(size - cur["size"]) < .5 or
                             kind == "text" and cur["kind"] != "heading")
            if joins:
                glue = "" if cur["text"].endswith("-") and text[:1].islower() else " "
                cur["text"] = (cur["text"][:-1] if not glue else cur["text"]) + glue + text
                cur["raw"] += " " + text
            else:
                if cur:
                    yield cur
                cur = {"kind": kind, "text": text, "raw": text, "size": size, "x": rect.x0}
    if cur:
        yield cur


def words(text):
    return collections.Counter(re.findall(r"\w+", text.lower()))


def main(pdf, out, only=None):
    out = pathlib.Path(out)
    for d in ("pages", "figures"):
        (out / d).mkdir(parents=True, exist_ok=True)
        for old in (out / d).glob("*.png"):
            old.unlink()
    doc = fitz.open(pdf)
    if doc.needs_pass:
        sys.exit("This PDF is password protected. Save an unlocked copy first.")
    sizes, fonts = collections.Counter(), collections.Counter()
    for page in doc:
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    sizes[round(s["size"], 1)] += len(s["text"])
                    fonts[bool(MATH.search(s["font"]))] += len(s["text"])
    body = sizes.most_common(1)[0][0] if sizes else 11
    original = [words(page.get_text()) for page in doc]
    for page in doc:  # Slides are often stored sideways: without this every position below would be wrong.
        if page.rotation:
            page.set_mediabox(page.cropbox)  # remove_rotation shifts a cropped page and cuts off its edge.
            page.remove_rotation()
    logos = repeated_pictures(doc)
    furniture, units, pages, lost_total = find_furniture(doc), [], [], 0

    first, last = 1, len(doc)
    if only:
        first, _, last = only.partition("-")
        first, last = int(first), int(last or first)
        if not 1 <= first <= last <= len(doc):
            sys.exit(f"Pages {only} do not exist: this PDF has {len(doc)} pages.")
    for n, page in enumerate(doc, 1):
        if not first <= n <= last:
            continue
        page.get_pixmap(dpi=130).save(out / "pages" / f"p{n:02}.png")
        dropped, raw, count = [], [], collections.Counter()

        def add(kind, text, **extra):
            letter = {"figure": "f", "scan": "s", "table_row": "t"}.get(kind, "u")
            count[letter] += 1
            units.append({"id": f"p{n}-{letter}{count[letter]}", "page": n, "kind": kind, "text": text, **extra})

        tables = [t for t in page.find_tables().tables if t.row_count > 1 and t.col_count > 1]
        boxes = [fitz.Rect(t.bbox) for t in tables]
        area = page.rect.get_area()
        in_table = lambda r: any((r & b).get_area() > .5 * r.get_area() for b in boxes)
        drawn = [r for r in page.cluster_drawings() if r.get_area() > .03 * area and r.width > 40 and r.height > 40 and not in_table(r)]
        shown = [i for i in page.get_image_info(hashes=True) if (i["digest"], tuple(round(v / 4) for v in i["bbox"])) not in logos]
        # A formula saved as a picture can be small, so only specks are ignored.
        pictures = [r for r in merge([fitz.Rect(i["bbox"]) & page.rect for i in shown]) if r.width > 14 and r.height > 7]
        maths = [m for m in formulas(page, latex=fonts[True] > fonts[False]) if not in_table(m)]
        figs = merge(drawn + pictures + maths, 0)
        ticks = []
        charts = [r + (-45, -25, 45, 25) for r in drawn]
        for p in paragraphs(page, boxes, furniture, dropped, body, charts, maths, ticks):
            raw.append(p["raw"])
            if p["kind"] == "heading":
                add("heading", p["text"])
            else:
                for s in sentences(BULLET.sub("", p["text"])):
                    add(p["kind"], s)
        for t in tables:
            rows = [[re.sub(r"\s+", " ", c or "").strip() for c in r] for r in t.extract()]
            raw += [" ".join(r) for r in rows]
            for r in rows[1:]:
                add("table_row", "; ".join(f"{h}: {c}" if h else c for h, c in zip(rows[0], r) if c), cells=r, head=rows[0])
            if len(rows) == 1:
                add("table_row", " | ".join(rows[0]))

        raw += [t for t, _ in ticks]
        text_chars = len(page.get_text().strip())
        annots = [a.info.get("content", "").strip() for a in page.annots() or []]
        for a in filter(None, annots):
            add("text", "Margin note: " + a)
        if any(a.type[0] == 15 for a in page.annots() or []) or (text_chars < 40 and (figs or page.get_drawings())):
            # Scanned, handwritten or inked: the text layer cannot be trusted, so the whole page must be read by eye.
            add("scan", "", needs_reading=True, image=f"pages/p{n:02}.png")
        else:
            for r in figs:
                name = f"figures/p{n:02}-{count['f'] + 1}.png"
                page.get_pixmap(clip=r + (-6, -6, 6, 6), dpi=220).save(out / name)
                add("figure", "", needs_reading=True, image=name)

        have = words(" ".join(raw + dropped).replace("- ", " "))
        lost = original[n - 1] - have
        lost_total += sum(lost.values())
        pages.append({"page": n, "furniture": dropped, "axis": [t for t, why in ticks if why == "axis"], "formulas": [t for t, why in ticks if why == "formula"], "lost_words": sorted(lost.elements()),
                      "blank": not text_chars and not figs and not page.get_drawings()})

    (out / "units.json").write_text(json.dumps(
        {"source": str(pdf), "part": f"pages {first}-{last} of {len(doc)}" if only else "", "pages": pages, "units": units}, ensure_ascii=False, indent=1))
    lines = [f"# Source units: {pathlib.Path(pdf).name}", ""]
    for p in pages:
        lines += [f"## Page {p['page']}" + (" (blank)" if p["blank"] else ""), ""]
        for u in (u for u in units if u["page"] == p["page"]):
            lines.append(f"- `{u['id']}` {u['kind']}: " + (u["text"] or f"**READ BY EYE** {u['image']}"))
        if p["furniture"]:
            lines.append(f"- (header or footer, not covered: {' | '.join(p['furniture'])})")
        if p["axis"]:
            lines.append(f"- (chart axis, read with the figure: {' | '.join(p['axis'])})")
        if p["formulas"]:
            lines.append(f"- (formula, read with the figure: {' | '.join(p['formulas'])})")
        lines.append("")
    (out / "units.md").write_text("\n".join(lines))
    eye = [u["id"] for u in units if u.get("needs_reading")]
    print(f"{len(pages)} pages, {len(units)} units. To read by eye: {', '.join(eye) or 'none'}")
    if lost_total:
        for p in pages:
            if p["lost_words"]:
                print(f"  page {p['page']}: words not captured: {' '.join(p['lost_words'][:40])}")
        print("Look at those page images and add what is missing to visual.json.")


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4) or not re.fullmatch(r"\d+(-\d+)?", (sys.argv + ["1"])[3]):
        sys.exit(__doc__)
    main(*sys.argv[1:])
