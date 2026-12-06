"""Table-structure variant of the reader page text (exploratory, after the midterm plan "A"; user decision 2026-12-02).
For every page the reader sees under P2, P3 (DeepSeek queries) and ORACLE, detect tables with PyMuPDF find_tables().
Pages without a detected table are not written (the reader keeps the original flattened text, so those prompts are
unchanged). For a page with tables, the text outside the tables is flattened exactly as before
(" ".join(text.split()) over the native block order) and each table is inserted as a Markdown table, on its own lines,
at the position of its first text block.
Usage: python md_pages.py CONF_ITEMS PAGES_JSON[,PAGES_JSON...] OUT_JSON"""
import json
import sys
from collections import defaultdict

import fitz

PIPES = ("P2", "P3", "ORACLE")


def inside(block, bbox):
    cx, cy = (block[0] + block[2]) / 2, (block[1] + block[3]) / 2
    return bbox[0] <= cx <= bbox[2] and bbox[1] <= cy <= bbox[3]


def cell(c):
    """Markdown cell: literal "|" escaped, line breaks as <br>, whitespace collapsed."""
    return "<br>".join(" ".join(x.split()) for x in str(c or "").splitlines()).replace("|", "\\|")


def to_md(t, prose_words=frozenset()):
    """Markdown table from the extracted cells (review 2026-12-02: to_markdown() leaves literal pipes unescaped).
    prose_words: words of the page text that md_page emits as prose. md_page keeps tables with >= 2 rows."""
    body = [list(r) for r in t.extract()]
    # None (a cell covered by a merged cell, or a plain gap: PyMuPDF does not tell them apart) is written as a blank
    # cell, so every cell's content appears once, as in the flattened text. Filling spans was tried and dropped
    # (reviews 2026-12-02/03 and advisor 2026-12-03): full filling inflated pages past the word budget, and
    # first-column label carrying could not separate spans from gaps reliably. Known limitation: a vertically merged
    # row label appears only in its first row.
    # Header row: an "external" header (t.header.external) lies above t.bbox, and its text is usually emitted as prose
    # already; writing t.header.names as well duplicated it on 80 pages (review and advisor 2026-12-03). But when the
    # block holding it has its centre inside t.bbox, that block is replaced by the table and the header text was lost
    # (19 tokens on 6 pages, e.g. year columns). So: the external header is the header row only when some of its words
    # are missing from the prose; otherwise the header row is the first extracted row (not repeated in the body).
    ext = [str(c or "") for c in t.header.names] if t.header.external else []
    if ext and set(" ".join(ext).split()) - prose_words:
        hdr = [cell(c) for c in ext]
    else:
        hdr, body = [cell(c) for c in body[0]], body[1:]
    rows = [hdr, ["---"] * len(hdr)] + [[cell(c) for c in r] for r in body]
    return "\n".join("|" + "|".join(r) + "|" for r in rows)


def md_page(page):
    """Return (text, n_tables); text is None when no table with at least 2 rows and 2 columns is found."""
    tabs = [t for t in page.find_tables().tables if t.row_count >= 2 and t.col_count >= 2]
    if not tabs:
        return None, 0
    blocks = [b for b in page.get_text("blocks") if b[6] == 0]   # image blocks: no text in get_text("text") either
    where = [next((i for i, t in enumerate(tabs) if inside(b, t.bbox)), None) for b in blocks]
    prose_words = frozenset(w for b, i in zip(blocks, where) if i is None for w in b[4].split())
    md = [to_md(t, prose_words) for t in tabs]
    out, buf, emitted = [], [], set()

    def flush():
        s = " ".join(" ".join(buf).split())
        if s:
            out.append(s)
        buf.clear()

    for b, hit in zip(blocks, where):
        if hit is None:
            buf.append(b[4])
        elif hit not in emitted:
            flush()
            out.append(md[hit])
            emitted.add(hit)
    flush()
    out += [md[i] for i in range(len(tabs)) if i not in emitted]
    return "\n\n".join(out), len(tabs)   # blank line between blocks: adjacent tables stay separate tables


def main(conf_items, pages_jsons, out_json):
    items = {i["question_id"]: i for i in json.load(open(conf_items, encoding="utf-8"))}
    need = defaultdict(set)
    for f in pages_jsons.split(","):
        for r in json.load(open(f, encoding="utf-8"))["rows"]:
            if r["pipeline"] in PIPES and r["question_id"] in items:
                need[items[r["question_id"]]["doc_path"]].update(int(p) for p in r["pages"])
    md, ntab, seen = {}, {}, 0
    for path, pages in sorted(need.items()):
        doc = fitz.open(path)
        doc_id = next(i["doc_id"] for i in items.values() if i["doc_path"] == path)
        for p in sorted(pages):
            seen += 1
            text, n = md_page(doc[p - 1])
            if text is not None:
                md[f"{doc_id}|{p}"], ntab[f"{doc_id}|{p}"] = text, n
    json.dump({"md": md, "n_tables": ntab, "pages_checked": seen}, open(out_json, "w", encoding="utf-8"),
              ensure_ascii=False)
    print("pages checked", seen, "pages with tables", len(md), "tables", sum(ntab.values()), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
