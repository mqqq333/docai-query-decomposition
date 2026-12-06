"""Exploratory (not pre-specified; user decision 2026-12-02): is the P3 > P2m evidence-page hit advantage concentrated on
questions whose evidence involves a table (has_table)?
1. Per subgroup: paired hit differences (per-question mean over evidence pages = 1/n_ev weighting), document-cluster
   bootstrap from e_analysis.boot_ci.
2. Interaction: page-level weighted linear model d = hit(treat) - hit(ref) on has_table, controlling for log n_ev,
   log doc pages, dataset and X (e5) - the H1 model with has_table as the tested term; wild cluster bootstrap p and
   CR1 SE from conf_analysis.slope_test.
3. Examples: table questions with an evidence page found by P3 but missed by P2m (rep 0), with sub-questions and
   paraphrases, in a seeded random order.
Usage: python e_table.py CONF_ITEMS CONF_QUERIES HITS_JSON OUT_MD [N_EXAMPLES]"""
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "pilot"))
from conf_analysis import hit_table, page_rows, slope_test  # noqa: E402
from e_analysis import boot_ci, fmt_pp  # noqa: E402

COMPARISONS = (("P3", "P2m"), ("P3", "P2"), ("P2m", "P2"))


def main(conf_items, conf_queries, hits_json, out_md, n_ex="15"):
    items = json.load(open(conf_items, encoding="utf-8"))
    qitems = json.load(open(conf_queries, encoding="utf-8"))["items"]
    if [a["question_id"] for a in items] != [b["question_id"] for b in qitems]:
        raise ValueError("conf_items and conf_queries are not aligned")
    hits = json.load(open(hits_json, encoding="utf-8"))
    hits = hits["rows"] if isinstance(hits, dict) else hits
    by = hit_table(items, hits, 0)
    hq = lambda qi, pl: float(np.mean([by[(qi, p)][pl] for p in items[qi]["evidence_pages"]]))
    out = ["# Table questions and the P3 vs P2m hit difference (exploratory, not pre-specified)", "",
           "| comparison | subset | n | diff (pp) [95% CI] |", "|---|---|---|---|"]
    for t, r in COMPARISONS:
        for name, keep in (("table", True), ("non-table", False)):
            qs = [i for i, it in enumerate(items) if bool(it["has_table"]) == keep]
            v = [hq(i, t) - hq(i, r) for i in qs]
            out.append(f"| {t} - {r} | {name} | {len(qs)} | {fmt_pp(*boot_ci(v, [items[i]['doc_id'] for i in qs]))} |")
    # interaction: has_table as the tested term, X (e5) moved into the covariates; has_table zeroed in Z
    it2 = [dict(it, has_table=0, TAB=float(it["has_table"])) for it in items]
    tab = lambda its, qi, x: np.array([its[i]["TAB"] for i in qi])
    out += ["", "Interaction (page-level weighted LPM; d on has_table | log n_ev, log doc pages, dataset, X_e5; "
            "wild cluster bootstrap):", "", "| d | effect of has_table (pp) | CR1 SE (pp) | two-sided p | n_q | docs |",
            "|---|---|---|---|---|---|"]
    for t, r in COMPARISONS:
        res = slope_test(it2, page_rows(items, hits, r, 0, t), 1.0, xkey="X_e5", extra=tab)
        out.append(f"| {t} - {r} | {100 * res['effect']:+.1f} | {100 * res['se_eff']:.1f} | {res['p_two']:.4f} | "
                   f"{res['n_q']} | {res['docs']} |")
    # examples
    ex = [i for i, it in enumerate(items) if it["has_table"]
          and any(by[(i, p)]["P3"] == 1 and by[(i, p)]["P2m"] == 0 for p in it["evidence_pages"])]
    random.Random(20261202).shuffle(ex)
    out += ["", f"Table questions with an evidence page found by P3 but missed by P2m: {len(ex)} "
            f"(of {sum(bool(it['has_table']) for it in items)}). First {n_ex} in seeded random order:", ""]
    for i in ex[:int(n_ex)]:
        it, rep = items[i], next(x for x in qitems[i]["reps"] if x["rep"] == 0)
        gained = [p for p in it["evidence_pages"] if by[(i, p)]["P3"] == 1 and by[(i, p)]["P2m"] == 0]
        out += [f"### {it['question_id']} ({it['dataset']}; evidence pages {it['evidence_pages']}; "
                f"P3-only: {gained})", "", f"- Q: {it['question']}"]
        out += [f"- sub: {s}" for s in rep["subqs"]] + [f"- para: {s}" for s in rep["paras"]] + [""]
    open(out_md, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out[:20]))


if __name__ == "__main__":
    main(*sys.argv[1:6])
