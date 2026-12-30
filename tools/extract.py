"""PDF -> numbered source units. Every word on every page ends up in a unit or in the visible 'furniture' list.

usage: extract.py input/notes.pdf work/notes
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


def find_furniture(doc):
    """Running headers, footers and page numbers: in the margin, and repeated on most pages."""
    seen = collections.defaultdict(set)
    for n, page in enumerate(doc):
        h = page.rect.height
        for b in page.get_text("blocks"):
            if b[6] == 0 and (b[3] < h * .08 or b[1] > h * .92):
                seen[squash(b[4])].add(n)
    need = max(2, round(len(doc) * .6))
    return {k for k, pages in seen.items() if len(pages) >= need or re.fullmatch(r"(page )?#( ?(/|of) ?#)?", k)}


def paragraphs(page, skip, furniture, dropped, body):
    """Text lines grouped into headings, bullets and paragraphs, in reading order."""
    h, marked = page.rect.height, False
    for block in page.get_text("dict", sort=True)["blocks"]:
        if block["type"] != 0:
            continue
        cur = None
        whole = " ".join("".join(s["text"] for s in l["spans"]) for l in block["lines"])
        margin = block["bbox"][3] < h * .08 or block["bbox"][1] > h * .92
        if margin and squash(whole) in furniture:
            dropped.append(whole.strip())
            continue
        for line in block["lines"]:
            rect = fitz.Rect(line["bbox"])
            mid = (rect.tl + rect.br) / 2
            text = "".join(s["text"] for s in line["spans"]).strip()
            if not text or any(mid in t for t in skip):
                continue
            if not re.search(r"\w", text):  # A bullet symbol on its own line: the next line is the item.
                marked = True
                continue
            size = max(s["size"] for s in line["spans"])
            bold = all(s["flags"] & 16 or "bold" in s["font"].lower() for s in line["spans"] if s["text"].strip())
            heading = len(text) < 90 and (size > body * 1.18 or (bold and not text.endswith((".", ","))))
            kind = "bullet" if marked or BULLET.match(text) else "heading" if heading else "text"
            marked = False
            joins = cur and (kind == cur["kind"] == "heading" and abs(size - cur["size"]) < .5 or
                             kind == "text" and cur["kind"] != "heading")
            if joins:
                glue = "" if cur["text"].endswith("-") and text[:1].islower() else " "
                cur["text"] = (cur["text"][:-1] if not glue else cur["text"]) + glue + text
                cur["raw"] += " " + text
            else:
                if cur:
                    yield cur
                cur = {"kind": kind, "text": text, "raw": text, "size": size}
        if cur:
            yield cur


def words(text):
    return collections.Counter(re.findall(r"\w+", text.lower()))


def main(pdf, out):
    out = pathlib.Path(out)
    for d in ("pages", "figures"):
        (out / d).mkdir(parents=True, exist_ok=True)
        for old in (out / d).glob("*.png"):
            old.unlink()
    doc = fitz.open(pdf)
    if doc.needs_pass:
        sys.exit("This PDF is password protected. Save an unlocked copy first.")
    sizes = collections.Counter()
    for page in doc:
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    sizes[round(s["size"], 1)] += len(s["text"])
    body = sizes.most_common(1)[0][0] if sizes else 11
    furniture, units, pages, lost_total = find_furniture(doc), [], [], 0

    for n, page in enumerate(doc, 1):
        page.get_pixmap(dpi=130).save(out / "pages" / f"p{n:02}.png")
        dropped, raw, count = [], [], collections.Counter()

        def add(kind, text, **extra):
            letter = {"figure": "f", "scan": "s", "table_row": "t"}.get(kind, "u")
            count[letter] += 1
            units.append({"id": f"p{n}-{letter}{count[letter]}", "page": n, "kind": kind, "text": text, **extra})

        tables = [t for t in page.find_tables().tables if t.row_count > 1 and t.col_count > 1]
        boxes = [fitz.Rect(t.bbox) for t in tables]
        for p in paragraphs(page, boxes, furniture, dropped, body):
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

        area = page.rect.get_area()
        text_chars = len(page.get_text().strip())
        figs = [fitz.Rect(i["bbox"]) & page.rect for i in page.get_image_info()]
        figs += [r for r in page.cluster_drawings() if not any((r & b).get_area() > .5 * r.get_area() for b in boxes if r.get_area())]
        figs = [r for r in figs if r.get_area() > .03 * area and r.width > 40 and r.height > 40]
        figs = [r for i, r in enumerate(figs) if not any(j != i and r in q and (r != q or j < i) for j, q in enumerate(figs))]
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
        lost = words(page.get_text()) - have
        lost_total += sum(lost.values())
        pages.append({"page": n, "furniture": dropped, "lost_words": sorted(lost.elements()),
                      "blank": not text_chars and not figs and not page.get_drawings()})

    (out / "units.json").write_text(json.dumps(
        {"source": str(pdf), "pages": pages, "units": units}, ensure_ascii=False, indent=1))
    lines = [f"# Source units: {pathlib.Path(pdf).name}", ""]
    for p in pages:
        lines += [f"## Page {p['page']}" + (" (blank)" if p["blank"] else ""), ""]
        for u in (u for u in units if u["page"] == p["page"]):
            lines.append(f"- `{u['id']}` {u['kind']}: " + (u["text"] or f"**READ BY EYE** {u['image']}"))
        if p["furniture"]:
            lines.append(f"- (header or footer, not covered: {' | '.join(p['furniture'])})")
        lines.append("")
    (out / "units.md").write_text("\n".join(lines))
    eye = [u["id"] for u in units if u.get("needs_reading")]
    print(f"{len(doc)} pages, {len(units)} units. To read by eye: {', '.join(eye) or 'none'}")
    if lost_total:
        for p in pages:
            if p["lost_words"]:
                print(f"  page {p['page']}: words not captured: {' '.join(p['lost_words'][:40])}")
        print("Look at those page images and add what is missing to visual.json.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
