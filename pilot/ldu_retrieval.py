"""LongDocURL practice docs: P2 / P2m / P3 page hits (same settings as p35_retrieval.py) + BM25 (E4).

Checks the power-simulation premise (P2 hit rate, loss) on LongDocURL. Practice docs only (ldu_split.json).
Usage: python ldu_retrieval.py SPLIT_JSON PDF_ROOT QUERIES_JSON OUT_DIR
"""
import glob
import json
import os
import sys
from collections import defaultdict

import fitz
import numpy as np
from sentence_transformers import SentenceTransformer

from p35_retrieval import rate, summarize
from p6a_embed import RETRIEVER
from retrieval import BM25, bm25_pages, build_chunks, rrf_pages


def main(split_path, root, queries_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    items = json.load(open(split_path, encoding="utf-8"))["practice_items"]
    qitems = json.load(open(queries_path, encoding="utf-8"))["items"]
    assert len(items) == len(qitems) and all(
        a["question_id"] == b["question_id"] for a, b in zip(items, qitems))
    paths = {os.path.basename(p)[:-4]: p for p in glob.glob(os.path.join(root, "**", "*.pdf"), recursive=True)}
    by_doc = defaultdict(list)
    for qi, (it, q) in enumerate(zip(items, qitems)):
        by_doc[it["doc_no"]].append((qi, it, q))
    retr = SentenceTransformer(RETRIEVER, device="cuda")
    hits, bm, skipped = [], [], 0
    for doc_no, its in sorted(by_doc.items()):
        doc = fitz.open(paths[doc_no])
        chunks = build_chunks(doc, "structure")
        c_emb = retr.encode([c["text"] for c in chunks], normalize_embeddings=True, batch_size=32)
        index = BM25([c["text"] for c in chunks])
        for qi, it, q in its:
            ps = it["evidence_pages"]
            got_b = bm25_pages(index, it["question"], chunks)
            got_p2 = rrf_pages(retr.encode([it["question"]], normalize_embeddings=True), c_emb, chunks)
            for p in ps:
                bm.append({"qi": qi, "page": p, "n_ev": len(ps), "B25": int(p in got_b), "P2": int(p in got_p2)})
            for r in q["reps"]:
                subqs, paras = r["subqs"], r["paras"]
                if not (1 <= len(subqs) == len(paras) == r["k"]):
                    skipped += 1  # parse failure -> fall back to the original question (= P2)
                    subqs = paras = []
                for pl, extra in (("P2", []), ("P2m", paras), ("P3", subqs)):
                    got = rrf_pages(retr.encode([it["question"]] + extra, normalize_embeddings=True), c_emb, chunks)
                    for p in ps:
                        hits.append({"qi": qi, "doc_id": it["doc_id"], "n_ev": len(ps), "page": p, "rep": r["rep"],
                                     "k": r["k"], "pipeline": pl, "hit": int(p in got)})
        print("practice", doc_no, len(its), flush=True)
    json.dump({"hits": hits, "bm25": bm}, open(os.path.join(out_dir, "ldu_practice_hits.json"), "w", encoding="utf-8"))
    b, d = np.array([x["B25"] for x in bm]), np.array([x["P2"] for x in bm])
    w = np.array([1 / x["n_ev"] for x in bm])
    L = ["# LongDocURL practice docs: retrieval pilot (bge-m3, structure chunks, page-level RRF M=20 c=60, K=5)",
         f"\n- {len(items)} questions / {len(by_doc)} docs; parse-failure fallbacks (question x rep): {skipped}",
         f"- page hit, unweighted: P2 {rate(d)}, BM25 {rate(b)}; only BM25 {rate(b * (1 - d))}, only P2 {rate(d * (1 - b))}",
         f"- page hit, 1/n_ev weighted: P2 {np.sum(w * d) / w.sum():.3f}, BM25 {np.sum(w * b) / w.sum():.3f}"]
    L += summarize(hits)
    open(os.path.join(out_dir, "ldu_retrieval_summary.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
