"""Exploratory baseline: BM25 (structure chunks, original question, K=5 pages) on practice docs.
Same questions and pages as p35_retrieval.py; CPU only. Compares with P2 hits from p35_practice_hits.json (rep 0).

Usage: python p35b_bm25.py SAMPLES_JSON DOCS_DIR QUERIES_JSON OUT_DIR
"""
import json
import os
import sys
from collections import defaultdict

import fitz
import numpy as np

from common import load_samples, parse_q, split_docs
from p6a_embed import usable
from retrieval import BM25, bm25_pages, build_chunks


def main(samples_path, docs_dir, queries_path, out_dir):
    samples = load_samples(samples_path)
    items = json.load(open(queries_path, encoding="utf-8"))["items"]
    _, practice = split_docs(samples)
    rows_q = [d for d in samples if d["doc_id"] in set(practice) and parse_q(d)[0]]
    assert len(rows_q) == len(items)
    by_doc = defaultdict(list)
    for qi, d in enumerate(rows_q):
        by_doc[d["doc_id"]].append((qi, d["question"], parse_q(d)[0]))
    hits = []
    for doc_id, qs in sorted(by_doc.items()):
        doc = fitz.open(os.path.join(docs_dir, doc_id))
        qs = [x for x in qs if all(usable(doc, p) for p in x[2])]
        if not qs:
            continue
        chunks = build_chunks(doc, "structure")
        index = BM25([c["text"] for c in chunks])
        for qi, q, ps in qs:
            got = bm25_pages(index, q, chunks)
            hits += [{"qi": qi, "doc_id": doc_id, "n_ev": len(ps), "page": p, "pipeline": "BM25", "hit": int(p in got)}
                     for p in ps]
    json.dump(hits, open(os.path.join(out_dir, "p35b_bm25_hits.json"), "w", encoding="utf-8"))
    p2 = {(h["qi"], h["page"]): h["hit"] for h in json.load(open(os.path.join(out_dir, "p35_practice_hits.json")))
          if h["pipeline"] == "P2" and h["rep"] == 0}
    lines = ["# Exploratory BM25 baseline on practice docs (structure chunks, original question, K=5)\n",
             "| subset | pages | BM25 | P2 (bge-m3) | both hit | only BM25 | only P2 |", "|---|---|---|---|---|---|---|"]
    for name, keep in (("all", lambda h: True), (">=2 evidence pages", lambda h: h["n_ev"] >= 2)):
        pr = [(h["hit"], p2[(h["qi"], h["page"])]) for h in hits if keep(h) and (h["qi"], h["page"]) in p2]
        b, d = np.array([x for x, _ in pr]), np.array([y for _, y in pr])
        lines.append(f"| {name} | {len(pr)} | {b.mean():.3f} | {d.mean():.3f} | {np.mean(b & d):.3f} | "
                     f"{np.mean(b & (1 - d)):.3f} | {np.mean((1 - b) & d):.3f} |")
    open(os.path.join(out_dir, "p35b_summary.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:5])
