"""Pilot step 1: can PyMuPDF extract usable text from every evidence page of the confirmatory set?

Usage: python p1_textlayer.py SAMPLES_JSON DOCS_DIR OUT_DIR
Outputs: OUT_DIR/p1_pages.csv (one row per question x evidence page), OUT_DIR/p1_summary.md
Pre-declared rule (theory.md v0.3, Stage 4 item 2): a question is dropped if ANY of its evidence
pages is unusable (fewer than MIN_CHARS characters, or garble ratio > MAX_GARBLE).
"""
import csv
import os
import re
import sys

import fitz  # PyMuPDF

from common import confirmatory_set, load_samples

MIN_CHARS = 50
MAX_GARBLE = 0.30
OK_CHARS = re.compile(r"[\w\s.,;:!?%()\[\]{}'\"/\\&$€£+\-–—=<>*#@|°·•…]", re.UNICODE)


def page_stats(page):
    text = page.get_text("text")
    stripped = "".join(text.split())
    n = len(stripped)
    if n == 0:
        return 0, 1.0
    bad = sum(1 for c in stripped if not OK_CHARS.match(c))  # U+FFFD is already not in OK_CHARS
    return n, bad / n


def main(samples_path, docs_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    conf = confirmatory_set(load_samples(samples_path))
    rows, missing_docs, open_cache = [], set(), {}
    for qi, (d, pages, srcs) in enumerate(conf):
        doc_id = d["doc_id"]
        path = os.path.join(docs_dir, doc_id)
        if not os.path.exists(path):
            missing_docs.add(doc_id)
            continue
        if doc_id not in open_cache:
            open_cache[doc_id] = fitz.open(path)
        doc = open_cache[doc_id]
        for p in pages:  # MMLongBench-Doc evidence pages are 1-based
            if not 1 <= p <= doc.page_count:
                rows.append([qi, doc_id, p, "", "", "page_out_of_range", sorted(srcs)])
                continue
            n, garble = page_stats(doc[p - 1])
            usable = n >= MIN_CHARS and garble <= MAX_GARBLE
            rows.append([qi, doc_id, p, n, round(garble, 4), "ok" if usable else "unusable", sorted(srcs)])

    with open(os.path.join(out_dir, "p1_pages.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["q_index", "doc_id", "page", "chars", "garble_ratio", "status", "sources"])
        w.writerows(rows)

    bad_q = {r[0] for r in rows if r[5] != "ok"}
    checked_q = {r[0] for r in rows}
    kept = len(checked_q - bad_q)
    with open(os.path.join(out_dir, "p1_summary.md"), "w", encoding="utf-8") as f:
        f.write("# Pilot step 1: text-layer check\n\n")
        f.write(f"- Rule: page usable iff chars >= {MIN_CHARS} and garble ratio <= {MAX_GARBLE}\n")
        f.write(f"- Confirmatory questions: {len(conf)}; checked: {len(checked_q)}; "
                f"missing PDFs: {len(missing_docs)} {sorted(missing_docs)[:5]}\n")
        f.write(f"- Evidence pages checked: {len(rows)}; unusable: {sum(r[5] != 'ok' for r in rows)}\n")
        f.write(f"- Questions with >=1 unusable evidence page (dropped): {len(bad_q)}\n")
        f.write(f"- **Questions kept: {kept}**\n\n## Unusable pages\n\n")
        for r in rows:
            if r[5] != "ok":
                f.write(f"- q{r[0]} {r[1]} p{r[2]}: chars={r[3]} garble={r[4]} ({r[5]}) {r[6]}\n")
    print(f"kept {kept} / {len(conf)} questions; unusable pages {sum(r[5] != 'ok' for r in rows)}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
