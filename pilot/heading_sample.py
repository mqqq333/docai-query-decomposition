"""Heading-detection precision spot check (practice docs only): random sample of detected heading lines with context.
Usage: python heading_sample.py MM_SAMPLES MM_DOCS_DIR LDU_SPLIT LDU_PDF_ROOT N_PER_DATASET OUT_MD
"""
import glob
import os
import random
import sys

import fitz

from chunking import mark_headings, read_lines
from common import load_samples, split_docs


def sample(paths, n, rng):
    cands = []
    for name, path in paths:
        doc = fitz.open(path)
        lines = read_lines(doc)
        body = mark_headings(lines, [t[1] for t in doc.get_toc()])
        for i, ln in enumerate(lines):
            if ln["heading"]:
                nxt = lines[i + 1]["text"] if i + 1 < len(lines) else ""
                cands.append((name, ln["page"], ln["text"], round(ln["size"], 1), body, ln["bold"], nxt))
    return len(cands), rng.sample(cands, min(n, len(cands)))


def main(mm_samples, mm_docs, ldu_split, ldu_root, n, out_md):
    import json
    rng = random.Random(20261201)
    _, practice = split_docs(load_samples(mm_samples))
    mm_paths = [(d, os.path.join(mm_docs, d)) for d in practice]
    pdfs = {os.path.basename(p)[:-4]: p for p in glob.glob(os.path.join(ldu_root, "**", "*.pdf"), recursive=True)}
    ldu_paths = [(d, pdfs[d[4:]]) for d in json.load(open(ldu_split, encoding="utf-8"))["practice_docs"]]
    L = ["# Heading-detection spot check (practice docs)\n"]
    for ds, paths in (("MMLongBench-Doc", mm_paths), ("LongDocURL", ldu_paths)):
        total, s = sample(paths, int(n), rng)
        L += [f"\n## {ds}: {total} detected heading lines in {len(paths)} docs; sample {len(s)}\n",
              "| # | doc | page | heading text | size / body | bold | next line |", "|---|---|---|---|---|---|---|"]
        for i, (name, p, t, size, body, bold, nxt) in enumerate(s, 1):
            clean = lambda v: v.replace("|", "/")[:90]
            L.append(f"| {i} | {name[:28]} | {p} | {clean(t)} | {size} / {body} | {int(bold)} | {clean(nxt)} |")
    open(out_md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:7])
