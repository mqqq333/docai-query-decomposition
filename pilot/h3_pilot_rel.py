"""H3 pilot, document-relative measure (theory.md "H3 的度量", fixed before this script was run).

For each P2-missed evidence page p* of question i (rep 0) in document D:
  s(q, p) = cos(e5("query: " q), e5 page p) on every page of D with text (350-word "passage: " windows, as X);
  z(q, p) = (s - mean_D(q)) / sd_D(q);   m_Q(p) = max_{q in Q} z(q, p);
  centred on the question's non-evidence pages N = D minus gold pages: m~_Q(p) = m_Q(p) - mean_{p' in N} m_Q(p');
  z~0(p) = z(q0, p) - mean_{p' in N} z(q0, p').
Output rows (same keys as h3_pilot.json, so h3_power.py can read either file):
  dsim_sub = m~_sub(p*) - z~0(p*),  dsim_para = m~_para(p*) - z~0(p*),  sim_orig = z~0(p*);
  paired H3(b) difference = dsim_sub - dsim_para = m~_sub - m~_para. Parse fallback -> both deltas 0, flagged.
Usage: python h3_pilot_rel.py MM_QUERIES MM_HITS MM_DOCS_DIR LDU_QUERIES LDU_HITS LDU_SPLIT LDU_PDF_ROOT OUT_JSON
"""
import glob
import json
import os
import sys

import fitz
import numpy as np
from sentence_transformers import SentenceTransformer

from h3_pilot import QPREFIX, missed_pages
from p6a_embed import X_MODELS, embed_page

MIN_CHARS = 50   # "page with text" = >= 50 non-whitespace chars (as the text-layer check); gold pages always kept


def doc_matrix(model, doc, keep):
    """(page numbers 1-based, page embedding matrix, eligible mask): all pages with text plus the gold pages in
    `keep`; eligible = has text (>= MIN_CHARS). Only eligible pages define mean / SD and the non-evidence set."""
    pages, embs, elig = [], [], []
    for i in range(len(doc)):
        t = " ".join(doc[i].get_text("text").split())
        n = len(t.replace(" ", ""))   # non-whitespace chars, as p1_textlayer.page_stats (D3)
        if n >= MIN_CHARS or (i + 1) in keep:
            pages.append(i + 1)
            embs.append(embed_page(model, X_MODELS["e5"][1], t))
            elig.append(n >= MIN_CHARS)
    return pages, np.array(embs), np.array(elig)


def rows_for(dataset, items, hits, open_doc, model):
    gold, gold_doc = {}, {}
    for h in hits:
        if h["rep"] == 0:
            gold.setdefault(h["qi"], set()).add(h["page"])
            gold_doc.setdefault(h["doc_id"], set()).add(h["page"])
    out, cache = [], {}
    for (qi, p), v in sorted(missed_pages(hits).items()):
        it = items[qi]
        assert sorted(x["rep"] for x in it["reps"]) == [0, 1, 2]
        r = next(x for x in it["reps"] if x["rep"] == 0)
        fb = not (1 <= len(r["subqs"]) == len(r["paras"]) == r["k"])
        if v["doc_id"] not in cache:
            cache[v["doc_id"]] = doc_matrix(model, open_doc(qi), gold_doc[v["doc_id"]])
        pages, E, elig = cache[v["doc_id"]]
        idx = {pg: j for j, pg in enumerate(pages)}
        non_ev = np.array([j for pg, j in idx.items() if pg not in gold[qi] and elig[j]], dtype=int)
        qs = [it["question"]] + ([] if fb else r["subqs"] + r["paras"])
        S = model.encode([QPREFIX + s for s in qs], normalize_embeddings=True) @ E.T       # (n_queries, pages)
        Se = S[:, elig]
        const = np.isclose(Se.max(1), Se.min(1), rtol=0, atol=1e-6)        # constant similarity -> SD undefined
        sd = Se.std(1, keepdims=True)
        if len(non_ev) == 0 or const.any():
            # measure undefined (no non-evidence page with text, or a query with constant similarity): flagged row,
            # excluded from the H3 tests and counted in the report
            out.append({"dataset": dataset, "doc_id": v["doc_id"], "qi": qi, "page": p, "n_ev": v["n_ev"],
                        "rec_P3": v["P3"], "rec_P2m": v["P2m"], "undefined": True, "fallback": fb})
            continue
        Z = (S - Se.mean(1, keepdims=True)) / sd
        cen = lambda m: m[idx[p]] - m[non_ev].mean()
        z0 = cen(Z[0])
        if fb:
            dsub = dpar = 0.0
        else:
            k = len(r["subqs"])
            dsub = cen(Z[1:1 + k].max(0)) - z0
            dpar = cen(Z[1 + k:].max(0)) - z0
        out.append({"dataset": dataset, "doc_id": v["doc_id"], "qi": qi, "page": p, "n_ev": v["n_ev"],
                    "rec_P3": v["P3"], "rec_P2m": v["P2m"], "dsim_sub": float(dsub), "dsim_para": float(dpar),
                    "sim_orig": float(z0), "fallback": fb, "doc_pages_used": int(elig.sum())})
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
    undefined = [x for x in rows if x.get("undefined")]
    rows = [x for x in rows if not x.get("undefined")]
    assert all(np.isfinite([x["dsim_sub"], x["dsim_para"], x["sim_orig"]]).all() for x in rows)
    print("undefined rows (excluded):", len(undefined), flush=True)
    json.dump(rows, open(out_json, "w", encoding="utf-8"), allow_nan=False)
    stem, ext = os.path.splitext(out_json)
    json.dump(undefined, open(stem + "_undefined" + (ext or ".json"), "w", encoding="utf-8"))
    for ds in ("MMLongBench-Doc", "LongDocURL"):
        r = [x for x in rows if x["dataset"] == ds]
        a = lambda f: np.array([x[f] for x in r], dtype=float)
        print(ds, "missed pages", len(r), "dsub mean/sd", a("dsim_sub").mean().round(3), a("dsim_sub").std().round(3),
              "sub - para mean", (a("dsim_sub") - a("dsim_para")).mean().round(3), "fallback", int(a("fallback").sum()),
              flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:9])
