"""H3 pilot (practice docs only): delta-sim_ext on pages that P2 missed (rep 0), for the H3 power simulation.

delta_sim_ext(page) = max over generated queries of cos(e5(query), e5(page)) - cos(e5(original), e5(page)),
e5-large-v2 ("query: " for questions, "passage: " windows for pages, as X). Computed for P3 sub-questions and
for P2m paraphrases. Parse-failure fallback (P3 = P2m = original) -> delta 0, flagged.
Output rows: dataset, doc_id, qi, page, n_ev, rec_P3, rec_P2m, dsim_sub, dsim_para, sim_orig, fallback.

Usage: python h3_pilot.py MM_QUERIES MM_HITS MM_DOCS_DIR LDU_QUERIES LDU_HITS LDU_SPLIT LDU_PDF_ROOT OUT_JSON
"""
import glob
import json
import os
import sys

import fitz
import numpy as np
from sentence_transformers import SentenceTransformer

from p6a_embed import X_MODELS, embed_page

QPREFIX = "query: "


def missed_pages(hits):
    by = {}
    for h in hits:
        if h["rep"] == 0:
            by.setdefault((h["qi"], h["page"]), {"doc_id": h["doc_id"], "n_ev": h["n_ev"]})[h["pipeline"]] = h["hit"]
    return {k: v for k, v in by.items() if v["P2"] == 0}


def rows_for(dataset, items, hits, open_doc, model):
    out, cache = [], {}
    for (qi, p), v in sorted(missed_pages(hits).items()):
        it = items[qi]
        assert sorted(x["rep"] for x in it["reps"]) == [0, 1, 2]
        r = next(x for x in it["reps"] if x["rep"] == 0)
        fb = not (1 <= len(r["subqs"]) == len(r["paras"]) == r["k"])
        key = (v["doc_id"], p)
        if key not in cache:
            doc = open_doc(qi)
            cache[key] = embed_page(model, X_MODELS["e5"][1], " ".join(doc[p - 1].get_text("text").split()))
        pe = cache[key]
        qs = [it["question"]] + ([] if fb else r["subqs"] + r["paras"])
        qe = model.encode([QPREFIX + s for s in qs], normalize_embeddings=True)
        sims = qe @ pe
        k = 0 if fb else len(r["subqs"])
        s0 = float(sims[0])
        dsub = 0.0 if fb else float(sims[1:1 + k].max() - s0)
        dpar = 0.0 if fb else float(sims[1 + k:].max() - s0)
        out.append({"dataset": dataset, "doc_id": v["doc_id"], "qi": qi, "page": p, "n_ev": v["n_ev"],
                    "rec_P3": v["P3"], "rec_P2m": v["P2m"], "dsim_sub": dsub, "dsim_para": dpar,
                    "sim_orig": s0, "fallback": fb})
    return out


def main(mm_q, mm_hits, mm_docs, ldu_q, ldu_hits, ldu_split, ldu_root, out_json):
    model = SentenceTransformer(X_MODELS["e5"][0], device="cuda")
    mm_items = json.load(open(mm_q, encoding="utf-8"))["items"]
    docs = {}
    mm_open = lambda qi: docs.setdefault(mm_items[qi]["doc_id"], fitz.open(os.path.join(mm_docs, mm_items[qi]["doc_id"])))
    rows = rows_for("MMLongBench-Doc", mm_items, json.load(open(mm_hits, encoding="utf-8")), mm_open, model)
    ldu_items = json.load(open(ldu_q, encoding="utf-8"))["items"]
    split_items = json.load(open(ldu_split, encoding="utf-8"))["practice_items"]
    assert [a["question_id"] for a in ldu_items] == [b["question_id"] for b in split_items]
    paths = {os.path.basename(p)[:-4]: p for p in glob.glob(os.path.join(ldu_root, "**", "*.pdf"), recursive=True)}
    ldu_open = lambda qi: docs.setdefault(split_items[qi]["doc_no"], fitz.open(paths[split_items[qi]["doc_no"]]))
    rows += rows_for("LongDocURL", ldu_items, json.load(open(ldu_hits, encoding="utf-8"))["hits"], ldu_open, model)
    json.dump(rows, open(out_json, "w", encoding="utf-8"))
    for ds in ("MMLongBench-Doc", "LongDocURL"):
        r = [x for x in rows if x["dataset"] == ds]
        a = lambda f: np.array([x[f] for x in r], dtype=float)
        print(ds, "missed pages", len(r), "rec_P3", a("rec_P3").mean().round(3), "dsim_sub mean/sd",
              a("dsim_sub").mean().round(4), a("dsim_sub").std().round(4), "dsim_sub - dsim_para mean",
              (a("dsim_sub") - a("dsim_para")).mean().round(4), "fallback", int(a("fallback").sum()), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:9])
