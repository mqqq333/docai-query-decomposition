"""Stage D (plan.md), E1 item list: all unanswerable MMLongBench-Doc questions on the confirmatory documents that are
in conf_items.json (theory.md E1: "所选文档上的全部不可回答题"; LongDocURL excluded, ~11 such questions).
No model calls, no outcomes. question_id = MMNA_{index in samples.json}.
Usage: python d_items.py MM_SAMPLES CONF_ITEMS_JSON OUT_ITEMS_JSON OUT_QLIST_JSON
(OUT_QLIST_JSON = the list-mode input of llm_queries.py)"""
import json
import os
import sys

from common import load_samples


def main(mm_samples, conf_items, out_items, out_qlist):
    items = json.load(open(conf_items, encoding="utf-8"))
    mm = [i for i in items if i["dataset"] == "MMLongBench-Doc"]
    docs = {i["doc_id"]: os.path.dirname(i["doc_path"]) for i in mm}
    na = [{"dataset": "MMLongBench-Doc", "doc_id": d["doc_id"], "doc_path": docs[d["doc_id"]] + "/" + d["doc_id"],
           "question_id": f"MMNA_{n}", "question": d["question"], "answer": d["answer"],
           "answer_format": d["answer_format"], "doc_type": d["doc_type"], "evidence_pages": [], "unanswerable": True}
          for n, d in enumerate(load_samples(mm_samples)) if d["answer"] == "Not answerable" and d["doc_id"] in docs]
    json.dump(na, open(out_items, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump([{k: i[k] for k in ("doc_id", "question_id", "question")} for i in na],
              open(out_qlist, "w", encoding="utf-8"), ensure_ascii=False)
    print("unanswerable questions", len(na), "docs", len({i["doc_id"] for i in na}))


if __name__ == "__main__":
    main(*sys.argv[1:5])
