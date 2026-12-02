"""Exploratory (post hoc, 2026-12-02): do paraphrase queries reinforce the pages the original question already found?
Compares each multi-query pipeline's top-5 page list with P2's (rep 0, max fusion, d_pages.json), confirmatory
questions only, questions where P3 or P2m fell back to the original question excluded.
Usage: python e_overlap.py D_PAGES_JSON CONF_ITEMS_JSON"""
import json
import sys
from collections import defaultdict

import numpy as np

from e_analysis import boot_ci


def main(pages_json, items_json):
    D = json.load(open(pages_json, encoding="utf-8"))
    items = {it["question_id"]: it for it in json.load(open(items_json, encoding="utf-8"))}
    by = defaultdict(dict)
    for r in D["rows"]:
        if r["question_id"] in items:
            by[r["question_id"]][r["pipeline"]] = r
    keep = [q for q, v in by.items() if not v["P3"]["fallback"] and not v["P2m"]["fallback"]]
    print(f"questions {len(by)}; without fallback in P3/P2m {len(keep)}")
    docs = [items[q]["doc_id"] for q in keep]
    ov = {}
    for pl in ("P2m", "P3"):
        ov[pl] = [len(set(by[q][pl]["pages"]) & set(by[q]["P2"]["pages"])) for q in keep]
        cnt = np.bincount(ov[pl], minlength=6)
        m, lo, hi = boot_ci(ov[pl], docs)
        print(f"{pl}: pages shared with P2 (of 5) mean {m:.2f} [{lo:.2f}, {hi:.2f}]; same five pages (any order) {cnt[5] / len(keep):.3f}; "
              f"distribution {dict(enumerate(cnt.tolist()))}")
    d = [a - b for a, b in zip(ov["P2m"], ov["P3"])]
    m, lo, hi = boot_ci(d, docs)
    print(f"P2m - P3 shared pages: {m:+.2f} [{lo:+.2f}, {hi:+.2f}] (doc bootstrap 95%)")
    # where do the new pages go: evidence or not
    for pl in ("P2m", "P3"):
        new_ev = new_all = 0
        for q in keep:
            ev = set(items[q]["evidence_pages"])
            new = set(by[q][pl]["pages"]) - set(by[q]["P2"]["pages"])
            new_all += len(new)
            new_ev += len(new & ev)
        print(f"{pl}: pages not in P2's list {new_all}, of which evidence {new_ev} ({new_ev / max(new_all, 1):.3f})")


if __name__ == "__main__":
    main(*sys.argv[1:3])
