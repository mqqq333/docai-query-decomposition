"""Evidence-page upper bound (oracle) reader input: for every confirmatory item, the gold evidence pages in page order,
with the same page text as d_pages.py (" ".join(page.get_text("text").split())). Output has the d_pages.json layout
(rows + texts) with pipeline "ORACLE", so scripts/d_reader_api.py reads it unchanged (each page still cut to
PAGE_WORDS words; unlike the retrieval pipelines, the number of pages equals the item's evidence-page count).
Usage: python oracle_pages.py CONF_ITEMS OUT_JSON"""
import json
import sys
from collections import defaultdict

import fitz


def main(conf_items, out_json):
    items = json.load(open(conf_items, encoding="utf-8"))
    by_doc = defaultdict(list)
    for it in items:
        by_doc[it["doc_path"]].append(it)
    rows, texts = [], {}
    for path, its in sorted(by_doc.items()):
        doc = fitz.open(path)
        for it in its:
            pages = sorted({int(p) for p in it["evidence_pages"]})
            for p in pages:
                texts.setdefault(f"{it['doc_id']}|{p}", " ".join(doc[p - 1].get_text("text").split()))
            rows.append({"question_id": it["question_id"], "dataset": it["dataset"], "doc_id": it["doc_id"],
                         "pipeline": "ORACLE", "pages": pages, "fallback": False})
    json.dump({"rows": rows, "texts": texts}, open(out_json, "w", encoding="utf-8"), ensure_ascii=False)
    print("questions", len(rows), "page texts", len(texts),
          "empty pages", sum(not t for t in texts.values()), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
