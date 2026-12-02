"""Pilot step 2: does structure-aware chunking actually differ from fixed chunking?

Usage: python p2_chunking.py SAMPLES_JSON DOCS_DIR OUT_DIR
Manipulation check only (no retrieval, no outcomes). Pre-declared rule (theory.md v0.3, E3):
if the median share of structure-chunk starts that do NOT coincide (within +/-TOL words) with a
fixed-chunk start is < 30%, E3 is cancelled.
Outputs: OUT_DIR/p2_docs.csv, OUT_DIR/p2_summary.md
"""
import bisect
import csv
import os
import statistics
import sys

import fitz

from chunking import fixed_chunks, mark_headings, read_lines, structure_chunks, word_stream
from common import load_samples, split_docs

TOL = 10


def novel_share(struct_starts, fixed_starts):
    if not struct_starts:
        return 0.0
    novel = 0
    for s in struct_starts:
        i = bisect.bisect_left(fixed_starts, s - TOL)
        if i >= len(fixed_starts) or fixed_starts[i] > s + TOL:
            novel += 1
    return novel / len(struct_starts)


def main(samples_path, docs_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    conf_docs, practice_docs = split_docs(load_samples(samples_path))
    rows = []
    for group, docs in (("confirmatory", conf_docs), ("practice", practice_docs)):
        for doc_id in docs:
            path = os.path.join(docs_dir, doc_id)
            if not os.path.exists(path):
                rows.append([group, doc_id, "missing"] + [""] * 8)
                continue
            doc = fitz.open(path)
            toc = [t[1] for t in doc.get_toc()]
            lines = read_lines(doc)
            body = mark_headings(lines, toc)
            words, _ = word_stream(lines)
            fx = fixed_chunks(len(words))
            st = structure_chunks(lines)
            share = novel_share([s for s, _, _ in st], [s for s, _ in fx])
            n_head = sum(ln["heading"] for ln in lines)
            rows.append([group, doc_id, "ok", doc.page_count, len(words), len(toc), n_head, body,
                         len(fx), len(st), round(share, 3)])
    with open(os.path.join(out_dir, "p2_docs.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["group", "doc_id", "status", "pages", "words", "toc_entries", "headings_detected",
                    "body_size", "fixed_chunks", "structure_chunks", "novel_boundary_share"])
        w.writerows(rows)

    with open(os.path.join(out_dir, "p2_summary.md"), "w", encoding="utf-8") as f:
        f.write("# Pilot step 2: chunking manipulation check\n\n")
        for group in ("confirmatory", "practice"):
            ok = [r for r in rows if r[0] == group and r[2] == "ok"]
            if not ok:
                continue
            shares = [r[10] for r in ok]
            heads = [r[6] for r in ok]
            f.write(f"## {group} ({len(ok)} docs)\n\n")
            f.write(f"- Docs with a PDF bookmark TOC: {sum(r[5] > 0 for r in ok)}\n")
            f.write(f"- Headings detected per doc: median {statistics.median(heads)}, "
                    f"docs with < 3 headings: {sum(h < 3 for h in heads)}\n")
            f.write(f"- Chunks per doc, fixed vs structure: median {statistics.median(r[8] for r in ok)} vs "
                    f"{statistics.median(r[9] for r in ok)}\n")
            f.write(f"- **Novel boundary share (structure starts not within +/-{TOL} words of a fixed start): "
                    f"median {statistics.median(shares):.2f}**, docs below 0.30: {sum(s < 0.30 for s in shares)}\n\n")
        missing = [r[1] for r in rows if r[2] == "missing"]
        f.write(f"Missing PDFs: {len(missing)}\n")
    print("done", len(rows), "docs")


if __name__ == "__main__":
    main(*sys.argv[1:4])
