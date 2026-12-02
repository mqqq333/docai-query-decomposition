"""Fixed-size (P1) and structure-aware (P2/P2m/P3) chunking over PyMuPDF text.

Pre-specified parameters (to be copied into theory.md v1):
- MAX_WORDS = 300 for both chunkers; fixed chunks overlap OVERLAP = 50 words.
- Heading line: 1-15 words, has a letter, does not end with '.', and
  (font size >= 1.15 x body size) or (bold and size >= body size) or matches a PDF bookmark title.
- Structure chunks: a new chunk starts at every heading; inside a section, whole PyMuPDF text blocks
  (paragraphs) are packed up to MAX_WORDS; a block longer than MAX_WORDS is split every MAX_WORDS words.
  A heading is never left alone: it joins the next block, so a chunk can reach MAX_WORDS + heading length.
  The chunk text is prefixed with its section heading (not counted as a boundary).
"""
from collections import Counter

MAX_WORDS = 300
OVERLAP = 50
HEADING_SIZE_RATIO = 1.15


def read_lines(doc):
    """Return line records in reading order: dict(page, block, text, size, bold)."""
    lines = []
    for pno, page in enumerate(doc, start=1):
        for b_i, block in enumerate(page.get_text("dict")["blocks"]):
            if block.get("type") != 0:
                continue
            for line in block["lines"]:
                spans = [s for s in line["spans"] if s["text"].strip()]
                if not spans:
                    continue
                text = " ".join(s["text"].strip() for s in spans)
                lines.append({
                    "page": pno, "block": (pno, b_i), "text": text,
                    "size": max(s["size"] for s in spans),
                    "bold": any(s["flags"] & 16 for s in spans),
                })
    return lines


def body_size(lines):
    c = Counter()
    for ln in lines:
        c[round(ln["size"] * 2) / 2] += len(ln["text"])
    return c.most_common(1)[0][0] if c else 0.0


def mark_headings(lines, toc_titles=()):
    body = body_size(lines)
    toc = {t.strip().lower() for t in toc_titles if t.strip()}
    for ln in lines:
        t = ln["text"].strip()
        words = t.split()
        looks = 1 <= len(words) <= 15 and any(ch.isalpha() for ch in t) and not t.endswith(".")
        styled = ln["size"] >= HEADING_SIZE_RATIO * body or (ln["bold"] and ln["size"] >= body)
        ln["heading"] = bool(looks and (styled or t.lower() in toc))
    return body


def word_stream(lines):
    """Global word list and the page of each word, in reading order."""
    words, pages = [], []
    for ln in lines:
        for w in ln["text"].split():
            words.append(w)
            pages.append(ln["page"])
    return words, pages


def fixed_chunks(n_words):
    """List of (start, end) word spans; stride MAX_WORDS - OVERLAP."""
    if n_words == 0:
        return []
    stride = MAX_WORDS - OVERLAP
    spans, s = [], 0
    while True:
        spans.append((s, min(s + MAX_WORDS, n_words)))
        if s + MAX_WORDS >= n_words:
            return spans
        s += stride


def structure_chunks(lines):
    """List of (start, end, heading) word spans following headings and text blocks."""
    # group consecutive non-heading lines of the same block into paragraphs
    items, pos = [], 0  # items: ("h"|"p", start, end, text)
    cur = None
    for ln in lines:
        n = len(ln["text"].split())
        if ln["heading"]:
            if cur:
                items.append(cur)
                cur = None
            items.append(("h", pos, pos + n, ln["text"]))
        else:
            if cur and cur[3] == ln["block"]:
                cur = ("p", cur[1], pos + n, ln["block"])
            else:
                if cur:
                    items.append(cur)
                cur = ("p", pos, pos + n, ln["block"])
        pos += n
    if cur:
        items.append(cur)

    chunks, heading = [], ""
    c_start = c_end = None
    heading_only = False  # current open chunk holds only a heading line

    def close():
        nonlocal c_start, c_end, heading_only
        if c_start is not None and c_end > c_start:
            chunks.append((c_start, c_end, heading))
        c_start = c_end = None
        heading_only = False

    for kind, s, e, payload in items:
        if kind == "h":
            if heading_only:  # consecutive headings (e.g. section > subsection): merge into one title chain
                c_end = e
                heading = f"{heading} > {payload}"
                continue
            close()
            heading = payload
            c_start, c_end, heading_only = s, e, True  # heading words open the section's first chunk
            continue
        if e - s > MAX_WORDS:  # long paragraph: split every MAX_WORDS; a lone heading joins the first piece
            if heading_only:
                start = c_start
                c_start = c_end = None
                heading_only = False
            else:
                close()
                start = s
            pieces = list(range(s, e, MAX_WORDS))
            for i, k in enumerate(pieces):
                chunks.append((start if i == 0 else k, min(k + MAX_WORDS, e), heading))
            continue
        if c_start is not None and not heading_only and (e - c_start) > MAX_WORDS:
            close()
        if c_start is None:
            c_start = s
        c_end = e
        heading_only = False
    close()
    return chunks
