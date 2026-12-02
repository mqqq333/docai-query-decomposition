"""Positive control, step 1 (theory.md v1 "阳性对照"), practice docs only: page pairs for synthetic two-page questions.

DEVIATION from theory.md v1 (logged 2026-12-02, decided from candidate counts only, before any outcome): the frozen
design merges two existing single-page text questions of a practice document. The practice docs hold only 76 such
questions (54 pairs on different pages, 1 below X = 0.060), so 40 near + 40 far pairs are impossible.
Now: pairs of usable pages of the same practice document; Qwen writes one question per page (pc_llm.py) and then
merges the two. Kept from the frozen design: practice docs only; X(pair) = 1 - cos(e5 page embeddings) (same
definition as X); near X < 0.060, far X > 0.144; 40 per class; the merge rule; the pass test.
Sampling: pages need the usable() text-layer check and >= MIN_WORDS words of full page text (the X text); pairs are drawn at random (seeded) with
at most MAX_PER_DOC pairs per document per class and each page used once per class; the whole pool is kept in a seeded random order.
Re-test batch (D11): optional EXCLUDE = comma-separated earlier pc_queries.json files; pages used by their questions are
left out (per class), so the new batch is generated from unseen page pairs.
Usage: python pc_pairs.py MM_SAMPLES MM_DOCS_DIR LDU_SPLIT LDU_PDF_ROOT OUT_JSON [EXCLUDE]
"""
import glob
import json
import os
import sys

import fitz
import numpy as np

from common import load_samples, split_docs
from p6a_embed import WINDOW, X_MODELS, usable
from pins import load_st

NEAR, FAR = 0.060, 0.144
MAX_PER_DOC, MIN_WORDS, MAX_WORDS = 2, 120, 900
SEED = 20261202


def embed_pages(model, prefix, texts):
    """Batched p6a_embed.embed_page: mean of normalised 350-word window embeddings, renormalised."""
    wins, owner = [], []
    for i, t in enumerate(texts):
        w = t.split()
        for j in range(0, max(len(w), 1), WINDOW):
            wins.append(prefix + " ".join(w[j:j + WINDOW])); owner.append(i)
    e = model.encode(wins, normalize_embeddings=True, batch_size=32)
    owner = np.array(owner)
    v = np.stack([e[owner == i].mean(0) for i in range(len(texts))])
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def main(mm_samples, mm_docs, ldu_split, ldu_root, out_json, exclude=""):
    seen = {"near": set(), "far": set()}
    for f in filter(None, exclude.split(",")):
        for it in json.load(open(f, encoding="utf-8"))["items"]:
            seen[it["cls"]] |= {(it["doc_id"], it["q1"]["page"]), (it["doc_id"], it["q2"]["page"])}
    print("excluded pages", {c: len(v) for c, v in seen.items()}, flush=True)
    model = load_st(X_MODELS["e5"][0])   # pinned revision (the 2026-12-02 run used refs/main = the same snapshot)
    _, practice = split_docs(load_samples(mm_samples))
    docs = [("MMLongBench-Doc", d, os.path.join(mm_docs, d)) for d in practice]
    paths = {os.path.basename(p)[:-4]: p for p in glob.glob(os.path.join(ldu_root, "**", "*.pdf"), recursive=True)}
    docs += [("LongDocURL", d, paths[d[4:]]) for d in json.load(open(ldu_split, encoding="utf-8"))["practice_docs"]]
    rng = np.random.default_rng(SEED)
    cands = {"near": [], "far": []}
    n_pages = 0
    for ds, doc_id, path in docs:
        doc = fitz.open(path)
        pages, texts, full = [], [], []
        for p in range(1, doc.page_count + 1):
            if not usable(doc, p):
                continue
            t = " ".join(doc[p - 1].get_text("text").split())  # full page text, as X (theory.md v1)
            words = t.split()
            if len(words) >= MIN_WORDS:
                pages.append(p); texts.append(" ".join(words[:MAX_WORDS])); full.append(t)
        n_pages += len(pages)
        if len(pages) < 2:
            continue
        E = embed_pages(model, X_MODELS["e5"][1], full)
        X = 1 - E @ E.T
        iu = np.triu_indices(len(pages), 1)
        for cls, mask in (("near", X[iu] < NEAR), ("far", X[iu] > FAR)):
            idx = np.flatnonzero(mask)
            rng.shuffle(idx)
            used, k = set(), 0
            for m in idx:
                i, j = iu[0][m], iu[1][m]
                if i in used or j in used or {(doc_id, pages[i]), (doc_id, pages[j])} & seen[cls]:
                    continue
                used |= {i, j}
                cands[cls].append({"dataset": ds, "doc_id": doc_id, "doc_path": path, "X": float(X[i, j]),
                                   "p1": {"page": pages[i], "text": texts[i]}, "p2": {"page": pages[j], "text": texts[j]}})
                k += 1
                if k == MAX_PER_DOC:
                    break
    out = []
    for cls, cs in cands.items():
        order = rng.permutation(len(cs))   # full pool in a fixed random order; pc_llm keeps the first 40 passing
        out += [dict(cs[o], cls=cls, rank=r) for r, o in enumerate(order)]
        print(cls, "candidate pairs", len(cs), "kept", len(order), "docs", len({cs[o]["doc_id"] for o in order}),
              "by dataset", {d: sum(cs[o]["dataset"] == d for o in order) for d in ("MMLongBench-Doc", "LongDocURL")},
              flush=True)
    print("docs", len(docs), "eligible pages", n_pages, flush=True)
    json.dump(out, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:7])
