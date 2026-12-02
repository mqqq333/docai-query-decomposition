"""Stage D (plan.md) reader inputs: the top-5 pages of P1 / P2 / P2m / P3 / B25 (rep 0, max fusion for P2m / P3 as in
D11) for the confirmatory items and the E1 unanswerable items, plus the full text of every retrieved page
(" ".join(page.get_text("text").split()), the same text as X and the H3 measure).
Same chunking, retriever and fallback rule as conf_retrieval.py; the answer-stage analysis checks these pages against
the hits of runs/conf_max for the confirmatory items.
Usage: python d_pages.py CONF_ITEMS CONF_QUERIES NA_ITEMS NA_QUERIES OUT_JSON"""
import json
import sys
from collections import defaultdict

import fitz
import numpy as np

from conf_retrieval import load
from p6a_embed import RETRIEVER
from pins import load_st
from retrieval import BM25, bm25_pages, build_chunks, max_pages

PIPES = ("P1", "P2", "P2m", "P3", "B25")


def main(conf_items, conf_queries, na_items, na_queries, out_json):
    items = load(conf_items, conf_queries) + load(na_items, na_queries)
    assert len({i["question_id"] for i in items}) == len(items)
    retr = load_st(RETRIEVER)
    by_doc = defaultdict(list)
    for it in items:
        by_doc[it["doc_path"]].append(it)
    rows, texts, fallbacks = [], {}, 0
    for n, (path, its) in enumerate(sorted(by_doc.items())):
        doc = fitz.open(path)
        ch = {kind: build_chunks(doc, kind) for kind in ("fixed", "structure")}
        emb = {kind: retr.encode([c["text"] for c in cs], normalize_embeddings=True, batch_size=32)
               for kind, cs in ch.items()}
        index = BM25([c["text"] for c in ch["structure"]])
        for it in its:
            r = next(x for x in it["reps"] if x["rep"] == 0)
            subqs, paras = r["subqs"], r["paras"]
            fb = not (1 <= len(subqs) == len(paras) == r["k"])
            if fb:
                fallbacks += 1
                subqs = paras = []
            q0 = retr.encode([it["question"]], normalize_embeddings=True)   # encoded as in conf_retrieval.py
            q = lambda extra: np.vstack([q0] + ([retr.encode(extra, normalize_embeddings=True)] if extra else []))
            got = {"P1": max_pages(q([]), emb["fixed"], ch["fixed"]),
                   "P2": max_pages(q([]), emb["structure"], ch["structure"]),
                   "P2m": max_pages(q(paras), emb["structure"], ch["structure"]),
                   "P3": max_pages(q(subqs), emb["structure"], ch["structure"]),
                   "B25": bm25_pages(index, it["question"], ch["structure"])}
            for pl in PIPES:
                pages = [int(p) for p in got[pl]]
                for p in pages:
                    texts.setdefault(f"{it['doc_id']}|{p}", " ".join(doc[p - 1].get_text("text").split()))
                rows.append({"question_id": it["question_id"], "dataset": it["dataset"], "doc_id": it["doc_id"],
                             "pipeline": pl, "pages": pages, "fallback": fb,
                             "hits": [p in pages for p in it["evidence_pages"]]})
        if n % 20 == 0:
            print("doc", n, "of", len(by_doc), flush=True)
    json.dump({"rows": rows, "texts": texts}, open(out_json, "w", encoding="utf-8"), ensure_ascii=False)
    print("questions", len(items), "rows", len(rows), "page texts", len(texts), "fallbacks", fallbacks, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:6])
