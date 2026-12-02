"""LongDocURL: dispersion X (full page text, e5 + gte) for eligible questions whose evidence pages are usable.
Gold evidence pages only; no retrieval, no outcomes. Output rows match p35_confirmatory_Xfull.json.
Usage: python ldu_X.py META_JSONL PDF_ROOT OUT_JSON
"""
import glob
import itertools
import json
import os
import sys

import fitz
import numpy as np
import torch
from sentence_transformers import SentenceTransformer

from p1_textlayer import MAX_GARBLE, MIN_CHARS, page_stats
from p6a_embed import X_MODELS, embed_page

TEXTLIKE = {"Text", "Layout", "Table"}


def main(meta, root, out_json):
    assert torch.cuda.is_available()
    rows = [json.loads(l) for l in open(meta, encoding="utf-8") if l.strip()]
    elig = [r for r in rows if r["answer_format"] != "None" and len(set(r["evidence_pages"])) >= 2
            and r["evidence_sources"] and set(r["evidence_sources"]) <= TEXTLIKE]
    paths = {os.path.basename(p)[:-4]: p for p in glob.glob(os.path.join(root, "**", "*.pdf"), recursive=True)}
    docs, kept, texts = {}, [], {}
    for r in elig:
        doc = docs.setdefault(r["doc_no"], fitz.open(paths[r["doc_no"]]))
        pages = sorted(set(r["evidence_pages"]))
        ok = all(1 <= p <= doc.page_count for p in pages)
        if ok:
            st = [page_stats(doc[p - 1]) for p in pages]
            ok = all(n >= MIN_CHARS and g <= MAX_GARBLE for n, g in st)
        if ok:
            kept.append((r, pages))
            for p in pages:
                texts.setdefault((r["doc_no"], p), " ".join(doc[p - 1].get_text("text").split()))
    X = {}
    for name, (mid, prefix) in X_MODELS.items():
        m = SentenceTransformer(mid, device="cuda")
        embs = {k: embed_page(m, prefix, t) for k, t in texts.items()}
        X[name] = [float(np.mean([1 - float(a @ b) for a, b in itertools.combinations(
            [embs[(r["doc_no"], p)] for p in pages], 2)])) for r, pages in kept]
        del m
    out = [{"dataset": "LongDocURL", "question_id": r["question_id"], "doc_id": "LDU_" + r["doc_no"],
            "n_ev": len(pages), "has_table": "Table" in r["evidence_sources"], "span": pages[-1] - pages[0],
            "task_tag": r["task_tag"], "X_e5": X["e5"][i], "X_gte": X["gte"][i]}
           for i, (r, pages) in enumerate(kept)]
    json.dump(out, open(out_json, "w", encoding="utf-8"))
    xe, xg = np.array(X["e5"]), np.array(X["gte"])
    print("kept", len(out), "docs", len({o["doc_id"] for o in out}), "pages", len(texts),
          "reliability r", round(float(np.corrcoef(xe, xg)[0, 1]), 3), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
