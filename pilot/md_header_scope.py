"""Scope of review round 7: on Markdown pages, how many tables have an external header (t.header.external) whose text
is also emitted as prose by md_page (its text blocks lie outside the table bbox)?
Usage: python md_header_scope.py CONF_ITEMS MD_PAGES OUT_JSON"""
import json
import sys

import fitz

from md_pages import inside

items = json.load(open(sys.argv[1], encoding="utf-8"))
path = {i["doc_id"]: i["doc_path"] for i in items}
keys = sorted(json.load(open(sys.argv[2], encoding="utf-8"))["md"])
out, n_ext, n_dup_pages = {}, 0, 0
docs = {}
for k in keys:
    doc_id, p = k.rsplit("|", 1)
    doc = docs.setdefault(doc_id, fitz.open(path[doc_id]))
    page = doc[int(p) - 1]
    tabs = [t for t in page.find_tables().tables if t.row_count >= 2 and t.col_count >= 2]
    blocks = [b for b in page.get_text("blocks") if b[6] == 0]
    rec = []
    for t in tabs:
        if not t.header.external:
            continue
        n_ext += 1
        hb = t.header.bbox
        # prose blocks (outside every table bbox) whose centre lies in the external header bbox: emitted twice
        dup = [b for b in blocks if inside(b, hb) and not any(inside(b, u.bbox) for u in tabs)]
        # of those, blocks that also extend clearly beyond the header bbox (dropping them would lose prose)
        wide = [b for b in dup if b[0] < hb[0] - 2 or b[2] > hb[2] + 2 or b[1] < hb[1] - 2 or b[3] > hb[3] + 2]
        rec.append({"header": [str(x) for x in t.header.names], "dup_blocks": len(dup), "dup_words": sum(len(b[4].split()) for b in dup),
                    "wide_blocks": len(wide)})
    if rec:
        out[k] = rec
        n_dup_pages += any(r["dup_blocks"] for r in rec)
json.dump(out, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("md pages", len(keys), "tables with external header", n_ext, "pages with external header", len(out),
      "pages with duplicated header text", n_dup_pages,
      "dup words", sum(r["dup_words"] for v in out.values() for r in v),
      "blocks extending beyond header bbox", sum(r["wide_blocks"] for v in out.values() for r in v), flush=True)
