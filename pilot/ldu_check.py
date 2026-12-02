"""LongDocURL feasibility: text layer + page-index check (no retrieval, no outcomes).

Eligible = answerable, >=2 distinct evidence pages, evidence_sources only Text/Layout/Table
(mapped to Pure-text / Generalized-text / Table). Pages are 1-based physical indices (README, App. D.2).
1. Text layer: same rule as p1_textlayer (MIN_CHARS, MAX_GARBLE) on every evidence page.
2. Page-index sanity: for short answers (<= 6 words, >= 3 chars, not a pure number), share of questions whose
   answer string occurs on some evidence page vs on pages shifted by -1 / +1 (an off-by-one would show up as
   a higher match rate for a shifted index).
Usage: python ldu_check.py META_JSONL PDF_ROOT OUT_MD
"""
import glob
import json
import os
import re
import sys
from collections import Counter

import fitz

from p1_textlayer import MAX_GARBLE, MIN_CHARS, page_stats

TEXTLIKE = {"Text", "Layout", "Table"}


def norm(s):
    return re.sub(r"\s+", " ", str(s).lower()).strip()


def main(meta, root, out_md):
    rows = [json.loads(l) for l in open(meta, encoding="utf-8") if l.strip()]
    elig = [r for r in rows if r["answer_format"] != "None" and len(set(r["evidence_pages"])) >= 2
            and r["evidence_sources"] and set(r["evidence_sources"]) <= TEXTLIKE]
    paths = {os.path.basename(p)[:-4]: p for p in glob.glob(os.path.join(root, "**", "*.pdf"), recursive=True)}
    docs, missing, bad_q, page_cache = {}, set(), set(), {}
    shift_hits = Counter(); n_short = 0
    for i, r in enumerate(elig):
        d = r["doc_no"]
        if d not in paths:
            missing.add(d); bad_q.add(i); continue
        doc = docs.setdefault(d, fitz.open(paths[d]))
        pages = sorted(set(r["evidence_pages"]))
        for p in pages:
            if not 1 <= p <= doc.page_count:
                bad_q.add(i); continue
            if (d, p) not in page_cache:
                n, g = page_stats(doc[p - 1])
                page_cache[(d, p)] = n >= MIN_CHARS and g <= MAX_GARBLE
            if not page_cache[(d, p)]:
                bad_q.add(i)
        a = norm(r["answer"])
        if 3 <= len(a) and len(a.split()) <= 6 and not re.fullmatch(r"[\d.,%\- ]+", a):
            n_short += 1
            for s in (-1, 0, 1):
                txt = " ".join(norm(doc[p - 1 + s].get_text("text")) for p in pages if 1 <= p + s <= doc.page_count)
                shift_hits[s] += a in txt
    kept = [r for i, r in enumerate(elig) if i not in bad_q]
    L = ["# LongDocURL feasibility: text layer and page index\n",
         f"- Eligible questions {len(elig)} in {len({r['doc_no'] for r in elig})} docs; PDFs found for "
         f"{len({r['doc_no'] for r in elig}) - len(missing)} docs (missing {len(missing)})",
         f"- Evidence pages checked {len(page_cache)}, usable {sum(page_cache.values())} "
         f"({sum(page_cache.values()) / max(len(page_cache), 1):.1%})",
         f"- **Questions kept (all evidence pages usable): {len(kept)} in {len({r['doc_no'] for r in kept})} docs**",
         f"- Kept, Text/Layout only (no Table): {sum(set(r['evidence_sources']) <= {'Text', 'Layout'} for r in kept)}",
         f"- #evidence pages among kept: {sorted(Counter(len(set(r['evidence_pages'])) for r in kept).items())}",
         f"- Page-index check on {n_short} short answers: answer found on evidence pages shifted by "
         f"-1: {shift_hits[-1]}, 0: {shift_hits[0]}, +1: {shift_hits[1]} (0 should be clearly highest)"]
    open(out_md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:4])
