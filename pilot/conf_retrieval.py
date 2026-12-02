"""Confirmatory retrieval (theory.md v1): page hits of P1 / P2 / P2m / P3 / B25 on the confirmatory items.

Same settings as the pilot (ldu_retrieval.py, p35_retrieval.py): bge-m3; P1 = fixed chunks, P2 / P2m / P3 =
structure chunks; page-level RRF (M = 20, c = 60), K = 5; B25 = BM25 on structure chunks with the original
question. P2m / P3 for every rep; parse failure (not 1 <= len(subqs) == len(paras) == k) -> fall back to the
original question (= P2), flagged. Equal-token-budget robustness (theory.md D4): P2m_tok / P3_tok = longest
prefix of the pipeline's full page ranking whose word count stays within the words of P2's 5 pages (P2_tok = P2). P1, P2, B25 do not depend on the rep and are stored once per rep for P2
(as in the pilot) and once (rep 0) for P1 / B25.
Hit rows: qi (index into conf_items), dataset, doc_id, question_id, page, n_ev, rep, k, pipeline, hit, fallback.
Usage: python conf_retrieval.py CONF_ITEMS_JSON CONF_QUERIES_JSON OUT_DIR
"""
import json
import os
import sys
from collections import defaultdict

import fitz
import numpy as np

from p6a_embed import RETRIEVER
from pins import load_st
from retrieval import BM25, FUSE, bm25_pages, build_chunks, rrf_pages


def token_prefix(ranking, pw, budget):
    """Pages from the top of `ranking` while their total word count stays <= budget (at least one page)."""
    out, used = [], 0
    for p in ranking:
        if out and used + pw[p] > budget:
            break
        out.append(p); used += pw[p]
    return set(out)


def load(items_json, queries_json):
    items = json.load(open(items_json, encoding="utf-8"))
    qitems = json.load(open(queries_json, encoding="utf-8"))["items"]
    assert [a["question_id"] for a in items] == [b["question_id"] for b in qitems]
    for it, q in zip(items, qitems):
        assert it["question"] == q["question"] and [r["rep"] for r in q["reps"]] == [0, 1, 2]
        it["reps"] = q["reps"]
    return items


def main(items_json, queries_json, out_dir, fusion="rrf"):
    """fusion: multi-query fusion for P2m / P3 (rrf = pre-registered, max = D11 fix); P1, P2 and the budget are single-query."""
    fuse = FUSE[fusion]
    os.makedirs(out_dir, exist_ok=True)
    items = load(items_json, queries_json)
    by_doc = defaultdict(list)
    for qi, it in enumerate(items):
        by_doc[(it["doc_id"], it["doc_path"])].append(qi)
    retr = load_st(RETRIEVER)
    hits, fallbacks = [], 0
    for n, ((doc_id, path), qis) in enumerate(sorted(by_doc.items())):
        doc = fitz.open(path)
        ch = {kind: build_chunks(doc, kind) for kind in ("fixed", "structure")}
        emb = {kind: retr.encode([c["text"] for c in cs], normalize_embeddings=True, batch_size=32)
               for kind, cs in ch.items()}
        index = BM25([c["text"] for c in ch["structure"]])
        pw = {p: len(doc[p - 1].get_text("text").split()) for p in range(1, doc.page_count + 1)}
        for qi in qis:
            it = items[qi]
            base = {"qi": qi, "dataset": it["dataset"], "doc_id": doc_id, "question_id": it["question_id"],
                    "n_ev": it["n_ev"]}
            q0 = retr.encode([it["question"]], normalize_embeddings=True)
            once = {"P1": rrf_pages(q0, emb["fixed"], ch["fixed"]),
                    "B25": bm25_pages(index, it["question"], ch["structure"])}
            for pl, got in once.items():
                hits += [dict(base, page=p, rep=0, k=0, pipeline=pl, hit=int(p in got), fallback=False)
                         for p in it["evidence_pages"]]
            budget = sum(pw[p] for p in rrf_pages(q0, emb["structure"], ch["structure"]))   # words of P2's 5 pages
            for r in it["reps"]:
                subqs, paras = r["subqs"], r["paras"]
                fb = not (1 <= len(subqs) == len(paras) == r["k"])
                if fb:
                    fallbacks += 1
                    subqs = paras = []
                for pl, extra in (("P2", []), ("P2m", paras), ("P3", subqs)):
                    qe = np.vstack([q0] + ([retr.encode(extra, normalize_embeddings=True)] if extra else []))
                    got = fuse(qe, emb["structure"], ch["structure"])
                    hits += [dict(base, page=p, rep=r["rep"], k=r["k"], pipeline=pl, hit=int(p in got), fallback=fb)
                             for p in it["evidence_pages"]]
                    if pl != "P2":   # equal-token-budget robustness (D4): longest prefix of the full ranking within budget
                        tok = token_prefix(fuse(qe, emb["structure"], ch["structure"], k=10 ** 9), pw, budget)
                        hits += [dict(base, page=p, rep=r["rep"], k=r["k"], pipeline=pl + "_tok", hit=int(p in tok),
                                      fallback=fb) for p in it["evidence_pages"]]
        if n % 20 == 0:
            print("doc", n, "of", len(by_doc), flush=True)
    json.dump(hits, open(os.path.join(out_dir, "conf_hits.json"), "w", encoding="utf-8"))
    print("questions", len(items), "docs", len(by_doc), "hit rows", len(hits),
          "parse-failure fallbacks (question x rep)", fallbacks, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
