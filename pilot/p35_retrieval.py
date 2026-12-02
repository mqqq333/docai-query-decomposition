"""Pilot steps 3-5 (part 2, GPU): P2 / P2m / P3 retrieval on practice docs + full-page X on confirmatory set.

1. Practice docs only: for every question whose evidence pages are all usable, page hits at K=5 for
   P2 (original question), P2m (original + k paraphrases), P3 (original + k sub-questions), RRF fusion,
   for each LLM rep. Measures the real loss P(P3 miss | P2 hit) that the power simulation needs.
2. Confirmatory questions kept by step 1: X on full page text (adviser 2026-12-01: no table masking),
   e5-large-v2 and gte-large. Gold evidence pages only; no retrieval, no outcomes.

Usage: python p35_retrieval.py SAMPLES_JSON DOCS_DIR QUERIES_JSON OUT_DIR [skip_x]
"""
import itertools
import json
import os
import sys
from collections import defaultdict

import fitz
import numpy as np
from sentence_transformers import SentenceTransformer

from common import confirmatory_set, load_samples, parse_q, split_docs
from p6a_embed import RETRIEVER, X_MODELS, embed_page, usable
from retrieval import build_chunks, rrf_pages


def rate(pairs):
    return round(float(np.mean(pairs)), 3) if len(pairs) else float("nan")


def summarize(hits):
    lines = []
    for subset, keep in (("all pages", lambda h: True), ("questions with >=2 evidence pages", lambda h: h["n_ev"] >= 2)):
        by = defaultdict(dict)
        for h in hits:
            if keep(h):
                by[(h["qi"], h["page"], h["rep"])][h["pipeline"]] = h["hit"]
        lines.append(f"\n## {subset}\n")
        lines.append("| rep | pages | P2 | P2m | P3 | P(P3 miss given P2 hit) | P(P3 hit given P2 miss) | "
                     "P(P2m miss given P2 hit) | P(P2m hit given P2 miss) | P(P3 miss given P2m hit) |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|")
        for rep in sorted({k[2] for k in by}):
            v = [x for k, x in by.items() if k[2] == rep]
            g = lambda p: np.array([x[p] for x in v])
            p2, pm, p3 = g("P2"), g("P2m"), g("P3")
            lines.append(f"| {rep} | {len(v)} | {rate(p2)} | {rate(pm)} | {rate(p3)} | "
                         f"{rate(1 - p3[p2 == 1])} | {rate(p3[p2 == 0])} | {rate(1 - pm[p2 == 1])} | "
                         f"{rate(pm[p2 == 0])} | {rate(1 - p3[pm == 1])} |")
    return lines


def main(samples_path, docs_dir, queries_path, out_dir, skip_x=""):
    os.makedirs(out_dir, exist_ok=True)
    samples = load_samples(samples_path)
    items = json.load(open(queries_path, encoding="utf-8"))["items"]
    # rebuild llm_queries.py's question list in the same order (questions are not unique keys:
    # two rows can share doc_id + question text), and match items by position
    _, practice = split_docs(samples)
    rows_q = [d for d in samples if d["doc_id"] in set(practice) and parse_q(d)[0]]
    assert len(rows_q) == len(items) and all(
        d["doc_id"] == it["doc_id"] and d["question"] == it["question"] for d, it in zip(rows_q, items))
    by_doc = defaultdict(list)
    for qi, it in enumerate(items):
        by_doc[it["doc_id"]].append((qi, it, parse_q(rows_q[qi])[0]))
    skipped = 0

    # ---- 1. practice retrieval
    retr = SentenceTransformer(RETRIEVER, device="cuda")
    hits = []
    for doc_id, its in sorted(by_doc.items()):
        doc = fitz.open(os.path.join(docs_dir, doc_id))
        its = [(qi, it, ps) for qi, it, ps in its if all(usable(doc, p) for p in ps)]
        if not its:
            continue
        chunks = build_chunks(doc, "structure")
        c_emb = retr.encode([c["text"] for c in chunks], normalize_embeddings=True, batch_size=32)
        for qi, it, ps in its:
            for r in it["reps"]:
                subqs, paras = r["subqs"], r["paras"]
                if not (1 <= len(subqs) == len(paras) == r["k"]):
                    # adviser 2026-12-01: parse failure -> P3 and P2m fall back to the original question (= P2)
                    skipped += 1
                    subqs = paras = []
                for pl, extra in (("P2", []), ("P2m", paras), ("P3", subqs)):
                    q_emb = retr.encode([it["question"]] + extra, normalize_embeddings=True)
                    got = rrf_pages(q_emb, c_emb, chunks)
                    for p in ps:
                        hits.append({"qi": qi, "doc_id": doc_id, "n_ev": len(ps), "page": p, "rep": r["rep"],
                                     "k": r["k"], "pipeline": pl, "hit": int(p in got)})
        print("practice", doc_id, len(its), flush=True)
    json.dump(hits, open(os.path.join(out_dir, "p35_practice_hits.json"), "w", encoding="utf-8"))
    summary = ["# Pilot steps 3-5: real loss on practice docs (bge-m3, structure chunks, RRF M=20 c=60, K=5)",
               f"\n(question x rep runs where P3/P2m fell back to the original question because the query lists "
               f"did not parse to equal length k: {skipped})"]
    summary += summarize(hits)
    open(os.path.join(out_dir, "p35_summary.md"), "w", encoding="utf-8").write("\n".join(summary) + "\n")
    print("\n".join(summary), flush=True)
    del retr
    if skip_x:
        return

    # ---- 2. full-page X on kept confirmatory questions
    kept, open_docs = [], {}
    for d, pages, srcs in confirmatory_set(samples):
        doc = open_docs.setdefault(d["doc_id"], fitz.open(os.path.join(docs_dir, d["doc_id"])))
        if all(usable(doc, p) for p in pages):
            kept.append((d, pages, srcs))
    texts = {}
    for d, pages, _ in kept:
        for p in pages:
            texts.setdefault((d["doc_id"], p), " ".join(open_docs[d["doc_id"]][p - 1].get_text("text").split()))
    X = {}
    for name, (mid, prefix) in X_MODELS.items():
        m = SentenceTransformer(mid, device="cuda")
        embs = {key: embed_page(m, prefix, t) for key, t in texts.items()}
        X[name] = [float(np.mean([1 - float(a @ b) for a, b in itertools.combinations(
            [embs[(d["doc_id"], p)] for p in pages], 2)])) for d, pages, _ in kept]
        del m
    rows = [{"q_index": i, "doc_id": d["doc_id"], "n_ev": len(pages), "has_table": "Table" in srcs,
             "span": pages[-1] - pages[0], "X_e5": X["e5"][i], "X_gte": X["gte"][i]}
            for i, (d, pages, srcs) in enumerate(kept)]
    json.dump(rows, open(os.path.join(out_dir, "p35_confirmatory_Xfull.json"), "w", encoding="utf-8"))
    xe, xg = np.array(X["e5"]), np.array(X["gte"])
    print("X_full reliability Pearson", round(float(np.corrcoef(xe, xg)[0, 1]), 3), "n", len(rows), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:6])
