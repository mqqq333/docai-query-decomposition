"""Confirmatory item list (theory.md v1): MMLongBench-Doc kept confirmatory questions (p35_confirmatory_Xfull.json,
same order as p35_retrieval.py) + LongDocURL kept questions on confirmatory docs (ldu_X.json minus practice docs).
Metadata only: no retrieval, no outcomes. doc_pages = the covariate used in size_check.py (p2_docs.csv pages for
MMLongBench-Doc, total_pages for LongDocURL).
Usage: python conf_items.py MM_SAMPLES MM_DOCS_DIR LDU_META_JSONL LDU_PDF_ROOT RUN_DIR OUT_JSON
"""
import csv
import glob
import json
import os
import sys

import fitz

from common import confirmatory_set, load_samples
from p6a_embed import usable


def main(mm_samples, mm_docs, ldu_meta, ldu_root, run_dir, out_json):
    J = lambda f: json.load(open(os.path.join(run_dir, f), encoding="utf-8"))
    samples = load_samples(mm_samples)
    kept, open_docs = [], {}
    for d, pages, srcs in confirmatory_set(samples):   # same filter and order as p35_retrieval.py
        doc = open_docs.setdefault(d["doc_id"], fitz.open(os.path.join(mm_docs, d["doc_id"])))
        if all(usable(doc, p) for p in pages):
            kept.append((d, pages, srcs))
    xrows = J("p35_confirmatory_Xfull.json")
    assert len(xrows) == len(kept)
    mm_pages = {r["doc_id"]: int(r["pages"]) for r in csv.DictReader(open(os.path.join(run_dir, "p2_docs.csv"), encoding="utf-8"))}
    items = []
    for (d, pages, srcs), x in zip(kept, xrows):
        assert (x["doc_id"], x["n_ev"], x["span"]) == (d["doc_id"], len(pages), pages[-1] - pages[0])
        items.append({"dataset": "MMLongBench-Doc", "doc_id": d["doc_id"], "doc_path": os.path.join(mm_docs, d["doc_id"]),
                      "question_id": f"MM_{x['q_index']}", "question": d["question"], "answer": d["answer"],
                      "answer_format": d["answer_format"], "doc_type": d["doc_type"], "evidence_pages": pages, "n_ev": len(pages),
                      "has_table": "Table" in srcs, "span": pages[-1] - pages[0], "doc_pages": mm_pages[d["doc_id"]],
                      "X_e5": x["X_e5"], "X_gte": x["X_gte"]})
    meta = {}
    for line in open(ldu_meta, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            meta[r["question_id"]] = r
    prac = set(J("ldu_split.json")["practice_docs"])
    paths = {os.path.basename(p)[:-4]: p for p in glob.glob(os.path.join(ldu_root, "**", "*.pdf"), recursive=True)}
    for x in J("ldu_X.json"):
        if x["doc_id"] in prac:
            continue
        m = meta[x["question_id"]]
        pages = sorted(set(m["evidence_pages"]))
        assert x["n_ev"] == len(pages)
        items.append({"dataset": "LongDocURL", "doc_id": x["doc_id"], "doc_path": paths[m["doc_no"]],
                      "question_id": x["question_id"], "question": m["question"], "answer": m["answer"],
                      "answer_format": m["answer_format"], "evidence_pages": pages, "n_ev": len(pages),
                      "has_table": x["has_table"], "span": x["span"], "doc_pages": int(m["total_pages"]),
                      "X_e5": x["X_e5"], "X_gte": x["X_gte"], "task_tag": x["task_tag"]})
    assert len({i["question_id"] for i in items}) == len(items)
    json.dump(items, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for ds in ("MMLongBench-Doc", "LongDocURL"):
        its = [i for i in items if i["dataset"] == ds]
        print(ds, "questions", len(its), "docs", len({i["doc_id"] for i in its}),
              "pages", sum(i["n_ev"] for i in its), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:7])
