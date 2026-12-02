"""Confirmatory H3 measures (theory.md v1 "H3 的度量") on P2-missed evidence pages (rep 0):
primary = document-relative (h3_pilot_rel.rows_for), secondary = raw e5 cosine (h3_pilot.rows_for).
Same code as the pilot; rows carry rec_P3 / rec_P2m, dsim_sub, dsim_para, sim_orig, fallback.
Usage: python conf_h3.py CONF_ITEMS_JSON CONF_QUERIES_JSON CONF_HITS_JSON OUT_DIR
"""
import json
import os
import sys

import fitz
import numpy as np

import h3_pilot
import h3_pilot_rel
from conf_retrieval import load
from p6a_embed import X_MODELS
from pins import load_st

DS = ("MMLongBench-Doc", "LongDocURL")


def qdist(model, it, _cache={}):
    """Sensitivity covariate (theory.md H3): mean e5 cosine distance of the rep-0 generated queries (sub-questions
    and paraphrases) to the original question; 0 for a parse fallback."""
    if it["question_id"] not in _cache:
        r = next(x for x in it["reps"] if x["rep"] == 0)
        if not (1 <= len(r["subqs"]) == len(r["paras"]) == r["k"]):
            _cache[it["question_id"]] = 0.0
        else:
            e = model.encode([h3_pilot.QPREFIX + s for s in [it["question"]] + r["subqs"] + r["paras"]],
                             normalize_embeddings=True)
            _cache[it["question_id"]] = float(np.mean(1 - e[1:] @ e[0]))
    return _cache[it["question_id"]]


def main(items_json, queries_json, hits_json, out_dir):
    items = load(items_json, queries_json)
    hits = json.load(open(hits_json, encoding="utf-8"))
    assert all(h["question_id"] == items[h["qi"]]["question_id"] and h["doc_id"] == items[h["qi"]]["doc_id"]
               for h in hits), "hits do not match conf_items order"
    model = load_st(X_MODELS["e5"][0])
    docs = {}
    open_doc = lambda qi: docs.setdefault(items[qi]["doc_path"], fitz.open(items[qi]["doc_path"]))
    for name, mod in (("rel", h3_pilot_rel), ("raw", h3_pilot)):
        rows = []
        for ds in DS:
            rows += mod.rows_for(ds, items, [h for h in hits if h["dataset"] == ds and h["pipeline"] in
                                             ("P2", "P2m", "P3")], open_doc, model)
        for x in rows:
            x["question_id"] = items[x["qi"]]["question_id"]
            x["qdist"] = qdist(model, items[x["qi"]])
        undefined = [x for x in rows if x.get("undefined")]
        rows = [x for x in rows if not x.get("undefined")]
        assert all(np.isfinite([x["dsim_sub"], x["dsim_para"], x["sim_orig"]]).all() for x in rows)
        json.dump(rows, open(os.path.join(out_dir, f"conf_h3_{name}.json"), "w", encoding="utf-8"), allow_nan=False)
        if name == "rel":
            json.dump(undefined, open(os.path.join(out_dir, "conf_h3_rel_undefined.json"), "w", encoding="utf-8"))
        for ds in DS:
            r = [x for x in rows if x["dataset"] == ds]
            print(name, ds, "missed pages", len(r), "undefined", sum(x["dataset"] == ds for x in undefined),
                  "fallback", sum(x["fallback"] for x in r), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
