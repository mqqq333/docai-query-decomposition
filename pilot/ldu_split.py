"""LongDocURL practice / confirmatory document split (theory.md v0.4: practice docs never enter confirmatory analysis).

Draws N_PRACTICE documents (fixed seed) from the documents that have kept questions in ldu_X.json; the kept
questions on those documents form the practice set. Metadata only: no retrieval, no outcomes.
Usage: python ldu_split.py META_JSONL LDU_X_JSON OUT_JSON
"""
import json
import sys

import numpy as np

SEED, N_PRACTICE = 20261201, 40


def main(meta_path, x_path, out_path):
    meta = {}
    for line in open(meta_path, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            meta[r["question_id"]] = r
    kept = json.load(open(x_path, encoding="utf-8"))
    docs = sorted({r["doc_id"] for r in kept})
    practice = sorted(np.random.default_rng(SEED).choice(docs, N_PRACTICE, replace=False).tolist())
    ps = set(practice)
    items = [{"doc_id": r["doc_id"], "doc_no": meta[r["question_id"]]["doc_no"], "question_id": r["question_id"],
              "question": meta[r["question_id"]]["question"],
              "evidence_pages": sorted(set(meta[r["question_id"]]["evidence_pages"]))}
             for r in kept if r["doc_id"] in ps]
    out = {"seed": SEED, "practice_docs": practice, "confirmatory_docs": sorted(set(docs) - ps),
           "practice_items": items}
    json.dump(out, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n_conf = sum(r["doc_id"] not in ps for r in kept)
    print(f"practice: {len(practice)} docs / {len(items)} questions / {sum(len(i['evidence_pages']) for i in items)} "
          f"pages; confirmatory: {len(docs) - len(practice)} docs / {n_conf} questions")


if __name__ == "__main__":
    main(*sys.argv[1:4])
