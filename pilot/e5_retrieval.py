"""E5 (theory.md, exploratory): page hits of P3-GPT = original question + GPT sub-questions (e5_gpt.py), max fusion
(D11), structure chunks, K = 5; parse failure -> original question only (= P2), flagged. Same encoding order as
conf_retrieval.py (original encoded alone, then the sub-questions). Compared downstream with P3 of runs/conf_max.
Hit rows: qi, dataset, doc_id, question_id, page, n_ev, rep (0), k, pipeline ("P3gpt"), hit, fallback, sub_words.
Usage: python e5_retrieval.py CONF_ITEMS_JSON GPT_QUERIES_JSON OUT_JSON"""
import json
import sys
from collections import defaultdict

import fitz
import numpy as np

from p6a_embed import RETRIEVER
from pins import load_st
from retrieval import build_chunks, max_pages


def main(items_json, gpt_json, out_json):
    items = json.load(open(items_json, encoding="utf-8"))
    g = {r["question_id"]: r for r in json.load(open(gpt_json, encoding="utf-8"))["items"]}
    assert set(g) == {i["question_id"] for i in items}, "GPT queries must cover every confirmatory question"
    retr = load_st(RETRIEVER)
    by_doc = defaultdict(list)
    for qi, it in enumerate(items):
        by_doc[it["doc_path"]].append(qi)
    hits = []
    for n, (path, qis) in enumerate(sorted(by_doc.items())):
        chunks = build_chunks(fitz.open(path), "structure")
        c_emb = retr.encode([c["text"] for c in chunks], normalize_embeddings=True, batch_size=32)
        for qi in qis:
            it = items[qi]
            r = g[it["question_id"]]["reps"][0]
            assert g[it["question_id"]]["question"] == it["question"]
            subqs = r["subqs"] if r["sub_ok"] else []
            q0 = retr.encode([it["question"]], normalize_embeddings=True)
            qe = np.vstack([q0] + ([retr.encode(subqs, normalize_embeddings=True)] if subqs else []))
            got = max_pages(qe, c_emb, chunks)
            hits += [{"qi": qi, "dataset": it["dataset"], "doc_id": it["doc_id"], "question_id": it["question_id"],
                      "page": p, "n_ev": it["n_ev"], "rep": 0, "k": r["k"], "pipeline": "P3gpt", "hit": int(p in got),
                      "fallback": not subqs, "sub_words": sum(len(s.split()) for s in subqs)}
                     for p in it["evidence_pages"]]
        if n % 50 == 0:
            print("doc", n, "of", len(by_doc), flush=True)
    json.dump(hits, open(out_json, "w", encoding="utf-8"))
    print("hit rows", len(hits), "fallback questions", len({h["qi"] for h in hits if h["fallback"]}), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
