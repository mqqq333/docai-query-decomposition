"""Dispersion X recomputed per question_id (theory.md "X"), as a binding check and for the table-free robustness X.

1. Main X (and the gte reliability X) again (e5, full page text, 350-word windows, mean pairwise cosine distance): must equal conf_items X_e5
   (and X_gte) within TOL for every question: X is bound to the right question and the pinned snapshots match.
2. Table-free X ("去表格版 X"): same definition on p6a_embed.page_text_without_tables.
Models are loaded at the pinned revisions (pins.py).
Usage: python conf_x.py CONF_ITEMS_JSON OUT_JSON   (writes {question_id: table-free X})
"""
import itertools
import json
import sys

import fitz
import numpy as np

from p6a_embed import X_MODELS, embed_page, page_text_without_tables
from pins import load_st

# e5 (main X, analysed): tight, so swapped X rows of the same document are caught (D9); gte (reliability only): the
# MMLongBench-Doc gte X was computed on Colab (other GPU / torch), observed drift 1.1e-3.
TOL, R_MIN = {"e5": 1e-5, "gte": 2e-3}, 0.999


def x_of(embs):
    return float(np.mean([1 - float(a @ b) for a, b in itertools.combinations(embs, 2)]))


def main(items_json, out_json):
    items = json.load(open(items_json, encoding="utf-8"))
    docs, out = {}, {}
    for name in ("gte", "e5"):
        model, pre = load_st(X_MODELS[name][0]), X_MODELS[name][1]
        full, notab, xf = {}, {}, []
        for it in items:
            doc = docs.setdefault(it["doc_path"], fitz.open(it["doc_path"]))
            for p in it["evidence_pages"]:
                key = (it["doc_path"], p)
                if key not in full:
                    full[key] = embed_page(model, pre, " ".join(doc[p - 1].get_text("text").split()))
                    if name == "e5":
                        notab[key] = embed_page(model, pre, page_text_without_tables(doc[p - 1]))
            xf.append(x_of([full[(it["doc_path"], p)] for p in it["evidence_pages"]]))
            if name == "e5":
                out[it["question_id"]] = x_of([notab[(it["doc_path"], p)] for p in it["evidence_pages"]])
        del model
        xf, ref = np.array(xf), np.array([it["X_" + name] for it in items])
        diff = np.abs(xf - ref)
        r = float(np.corrcoef(xf, ref)[0, 1])
        print(name, "recomputed vs stored X: Pearson r", round(r, 6), "max |diff| by dataset",
              {ds: f"{diff[[it['dataset'] == ds for it in items]].max():.1e}" for ds in ("MMLongBench-Doc", "LongDocURL")},
              flush=True)
        bad = [items[i]["question_id"] for i in np.flatnonzero(diff >= TOL[name])]
        assert not bad and r >= R_MIN, f"X_{name} binding check failed: r = {r:.5f}, |diff| >= {TOL[name]} for {bad[:10]}"
    json.dump(out, open(out_json, "w", encoding="utf-8"))
    x = np.array([out[it["question_id"]] for it in items]); xm = np.array([it["X_e5"] for it in items])
    print("X binding check passed for", len(items), "questions | table-free X Pearson r with main X",
          round(float(np.corrcoef(x, xm)[0, 1]), 3), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
