"""Positive-control failure diagnosis (theory.md "阳性对照失败：先查实现"; diagnostic only, no pass test, no alternative
fusion is scored). Rep 0, P2m and P3: for every evidence page, its page rank in each query's top-RRF_M chunk list
(None = absent), the number of lists that contain it, and the same for the 5 fused winners.
Usage: python pc_diag.py PC_QUERIES_JSON OUT_JSON"""
import json
import os
import sys
from collections import defaultdict

import fitz
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from p6a_embed import RETRIEVER  # noqa: E402
from pins import load_st  # noqa: E402
from retrieval import RRF_M, build_chunks, rrf_pages  # noqa: E402


def page_ranks(sims_j, chunks):
    """Page -> rank (0-based, by best chunk) within one query's top RRF_M chunks, as rrf_pages counts it."""
    out = {}
    for r, ci in enumerate(np.argsort(-sims_j, kind="stable")[:RRF_M]):
        for p in chunks[ci]["pages"]:
            out.setdefault(p, r)
    return out


def main(queries_json, out_json):
    items = json.load(open(queries_json, encoding="utf-8"))["items"]
    retr = load_st(RETRIEVER)
    by_doc = defaultdict(list)
    for it in items:
        by_doc[it["doc_path"]].append(it)
    rows = []
    for path, its in sorted(by_doc.items()):
        chunks = build_chunks(fitz.open(path), "structure")
        c_emb = retr.encode([c["text"] for c in chunks], normalize_embeddings=True, batch_size=32)
        for it in its:
            r = next(x for x in it["reps"] if x["rep"] == 0)
            if not (1 <= len(r["subqs"]) == len(r["paras"]) == r["k"]):
                continue
            for pl, extra in (("P2m", r["paras"]), ("P3", r["subqs"])):
                qe = retr.encode([it["question"]] + extra, normalize_embeddings=True)
                got = rrf_pages(qe, c_emb, chunks)
                ranks = [page_ranks(c_emb @ q, chunks) for q in qe]
                desc = lambda p: {"page": p, "ranks": [rk.get(p) for rk in ranks], "n_lists": sum(p in rk for rk in ranks)}
                rows.append({"pc_id": it["pc_id"], "cls": it["cls"], "pipeline": pl, "k": r["k"],
                             "evidence": [dict(desc(p), hit=int(p in got)) for p in (it["q1"]["page"], it["q2"]["page"])],
                             "winners": [desc(p) for p in got]})
    json.dump(rows, open(out_json, "w", encoding="utf-8"))
    print("rows", len(rows))


if __name__ == "__main__":
    main(*sys.argv[1:3])
