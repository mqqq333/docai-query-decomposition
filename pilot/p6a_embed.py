"""Pilot step 6a (GPU) + step 4 (measurement reliability).

1. Practice documents only: P1 (fixed) and P2 (structure) single-query retrieval with the retrieval
   model; per (question, evidence page) hit at K=5 pages. Feeds the power simulation's base rates.
2. Confirmatory questions kept by step 1: dispersion X = mean pairwise cosine distance between
   evidence-page embeddings (table regions removed), computed with two external models
   (step 4 reliability check). Uses gold evidence pages only, no retrieval, no outcomes.

Usage: python p6a_embed.py SAMPLES_JSON DOCS_DIR OUT_DIR
"""
import itertools
import json
import os
import sys

import fitz
import numpy as np
import torch
from sentence_transformers import SentenceTransformer

from common import confirmatory_set, load_samples, parse_q, split_docs
from p1_textlayer import MAX_GARBLE, MIN_CHARS, page_stats
from retrieval import build_chunks, retrieve_pages

RETRIEVER = "BAAI/bge-m3"
X_MODELS = {"e5": ("intfloat/e5-large-v2", "passage: "), "gte": ("thenlper/gte-large", "")}
WINDOW = 350  # words per window when embedding a whole page


def usable(doc, p):
    if not 1 <= p <= doc.page_count:
        return False
    n, g = page_stats(doc[p - 1])
    return n >= MIN_CHARS and g <= MAX_GARBLE


def page_text_without_tables(page):
    try:
        boxes = [fitz.Rect(t.bbox) for t in page.find_tables().tables]
    except Exception:
        boxes = []
    keep = []
    for x0, y0, x1, y1, text, _, btype in page.get_text("blocks"):
        if btype != 0:
            continue
        area = max((x1 - x0) * (y1 - y0), 1e-6)
        # explicit overlap (fitz.Rect.intersect mutates in place)
        if any(max(0.0, min(x1, b.x1) - max(x0, b.x0)) * max(0.0, min(y1, b.y1) - max(y0, b.y0)) > 0.5 * area
               for b in boxes):
            continue
        keep.append(text)
    txt = " ".join(" ".join(keep).split())
    return txt if len("".join(txt.split())) >= MIN_CHARS else " ".join(page.get_text("text").split())


def embed_page(model, prefix, text):
    words = text.split()
    wins = [" ".join(words[i:i + WINDOW]) for i in range(0, max(len(words), 1), WINDOW)]
    e = model.encode([prefix + w for w in wins], normalize_embeddings=True)
    v = e.mean(axis=0)
    return v / np.linalg.norm(v)


def main(samples_path, docs_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    if not torch.cuda.is_available():
        sys.exit("no usable CUDA device")
    dev = "cuda"
    torch.ones(2, device=dev).sum().item()  # fail fast if the wheel has no kernels for this GPU
    print("device", dev, torch.__version__, torch.cuda.get_device_name(0), flush=True)
    samples = load_samples(samples_path)
    _, practice_docs = split_docs(samples)

    # ---- 1. practice retrieval (P1, P2)
    retr = SentenceTransformer(RETRIEVER, device=dev)
    hits = []
    for doc_id in practice_docs:
        doc = fitz.open(os.path.join(docs_dir, doc_id))
        qs = []
        for d in samples:
            if d["doc_id"] != doc_id:
                continue
            pages, srcs = parse_q(d)
            if pages and all(usable(doc, p) for p in pages):
                qs.append((d, pages, srcs))
        if not qs:
            continue
        q_emb = retr.encode([d["question"] for d, _, _ in qs], normalize_embeddings=True)
        for kind, pl in (("fixed", "P1"), ("structure", "P2")):
            chunks = build_chunks(doc, kind)
            if not chunks:
                continue
            c_emb = retr.encode([c["text"] for c in chunks], normalize_embeddings=True, batch_size=32)
            for qi, (d, pages, srcs) in enumerate(qs):
                got = retrieve_pages(q_emb[qi], c_emb, chunks)
                for p in pages:
                    hits.append({"doc_id": doc_id, "question": d["question"], "n_ev": len(pages),
                                 "sources": sorted(srcs), "page": p, "pipeline": pl, "hit": int(p in got)})
        print("practice", doc_id, len(qs), flush=True)
    with open(os.path.join(out_dir, "p6a_practice_hits.json"), "w", encoding="utf-8") as f:
        json.dump(hits, f)
    del retr

    # ---- 2. dispersion X on kept confirmatory questions (two external models)
    conf = confirmatory_set(samples)
    kept, open_docs = [], {}
    for d, pages, srcs in conf:
        doc = open_docs.setdefault(d["doc_id"], fitz.open(os.path.join(docs_dir, d["doc_id"])))
        if all(usable(doc, p) for p in pages):
            kept.append((d, pages, srcs))
    texts = {}
    for d, pages, _ in kept:
        doc = open_docs[d["doc_id"]]
        for p in pages:
            texts.setdefault((d["doc_id"], p), page_text_without_tables(doc[p - 1]))
    X = {name: {} for name in X_MODELS}
    for name, (mid, prefix) in X_MODELS.items():
        m = SentenceTransformer(mid, device=dev)
        embs = {key: embed_page(m, prefix, t) for key, t in texts.items()}
        for qi, (d, pages, _) in enumerate(kept):
            vs = [embs[(d["doc_id"], p)] for p in pages]
            dists = [1 - float(a @ b) for a, b in itertools.combinations(vs, 2)]
            X[name][qi] = float(np.mean(dists))
        del m
    rows = [{"q_index": qi, "doc_id": d["doc_id"], "doc_type": d["doc_type"], "n_ev": len(pages),
             "has_table": "Table" in srcs, "span": pages[-1] - pages[0],
             "X_e5": X["e5"][qi], "X_gte": X["gte"][qi]}
            for qi, (d, pages, srcs) in enumerate(kept)]
    with open(os.path.join(out_dir, "p6a_confirmatory_X.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f)
    print("done: practice hit rows", len(hits), "confirmatory questions", len(rows), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
