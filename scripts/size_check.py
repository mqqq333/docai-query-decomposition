"""Size / power check of the confirmatory estimator WITH covariates on the real v0.4 design (theory.md v0.4 item 5).

Design: MMLongBench-Doc confirmatory 136 q + LongDocURL confirmatory 791 q (pages, X, n_ev, has_table,
doc pages, dataset). Null and alternative data generated as in pilot/p6g_power_final.py (dataset-specific
P2 / doc SD / loss / mean gain). Covariates in Z: intercept, log n_ev, has_table, log doc pages, dataset dummy.
Usage: python size_check.py RUN_DIR LDU_META_JSONL [N_SIMS] [N_BOOT] [cr1|wcr3] [P2|P2m]   (cr1 = pre-registered test)
Columns: one-sided rejection rates (support at .05 and at the Holm worst case .0167; falsification always at .05),
then the four pre-registered outcomes from wcr_analysis.decide with the Holm worst-case support threshold.
"""
import csv
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pilot"))
from p6b_power import SESOI, expit, logit, practice_params  # noqa: E402
from p6c_power_continuous import p3_given, page_design  # noqa: E402
from p6g_power_final import rep0_stats  # noqa: E402
from wcr_analysis import collapse_questions, decide, wcr, wcr3  # noqa: E402

ALPHAS = (0.05, 0.05 / 3)
OUTCOMES = ("supported", "positive but below SESOI", "falsified", "inconclusive")


def main(run_dir, ldu_meta, n_sims=1000, n_boot=399, method="cr1", ref="P2"):
    n_sims, n_boot = int(n_sims), int(n_boot)
    test = {"wcr3": wcr3, "cr1": wcr}[method]
    J = lambda *p: json.load(open(os.path.join(run_dir, *p), encoding="utf-8"))
    split = J("ldu_split.json")
    prac = set(split["practice_docs"])
    mm_rows = J("p35_confirmatory_Xfull.json")
    for r in mm_rows:
        r["dataset"] = "MMLongBench-Doc"
    ldu_rows = [r for r in J("ldu_X.json") if r["doc_id"] not in prac]
    pages = {r["doc_id"]: int(r["pages"]) for r in csv.DictReader(open(os.path.join(run_dir, "p2_docs.csv"), encoding="utf-8"))}
    for line in open(ldu_meta, encoding="utf-8"):
        if line.strip():
            m = json.loads(line)
            pages["LDU_" + m["doc_no"]] = int(m["total_pages"])
    rows = mm_rows + ldu_rows
    doc, x, q, n_docs, n_q, xq_all, ne = page_design(rows)
    qrow = [rows[i] for i in q]
    ds = np.array([r["dataset"] for r in qrow])
    Z = np.column_stack([np.ones(len(x)), np.log(ne), [float(r["has_table"]) for r in qrow],
                         np.log([pages[r["doc_id"]] for r in qrow]), (ds == "LongDocURL").astype(float)])
    w = 1.0 / ne
    q15, q85 = np.quantile(xq_all, [0.15, 0.85])
    span = q85 - q15
    z = (x - q15) / span
    mm = rep0_stats(J("pagerrf2", "p35_practice_hits.json"), ref=ref)
    mm["sd"] = practice_params(J("p6a_practice_hits.json"))["sd_doc_logit"]
    ldu = rep0_stats(J("ldu_practice", "ldu_practice_hits.json")["hits"], ref=ref)
    pars = {"MMLongBench-Doc": mm, "LongDocURL": ldu}
    a = np.array([logit(pars[d]["p2"]) for d in ds])
    loss0 = np.array([pars[d]["loss"] for d in ds]); g0 = np.array([pars[d]["gain"] for d in ds])
    doc_ds = dict(zip(doc, ds))
    sd_doc = np.array([pars[doc_ds[i]]["sd"] for i in range(n_docs)])
    rng = np.random.default_rng(20261204)
    L = ["# Size and power of the confirmatory estimator with covariates (v0.4 design)\n",
         f"- {n_q} questions / {n_docs} docs / {len(x)} pages; Z = intercept, log n_ev, has_table, log doc pages, "
         f"dataset; weights 1/n_ev (collapsed to question means); test {method}; reference {ref} (H1: P2, H1b: P2m); {n_sims} sims x {n_boot} Rademacher draws; SESOI {SESOI}\n",
         "| delta | support a=.05 | support Holm | falsified a=.05 | supported | positive < SESOI | falsified | inconclusive | undefined tests |",
         "|---|---|---|---|---|---|---|---|---|"]
    for delta in (0.0, SESOI, 0.10):
        cnt = {al: [0, 0] for al in ALPHAS}
        outc = {k: 0 for k in OUTCOMES}
        undef = 0
        for _ in range(n_sims):
            p2 = expit(a + (rng.normal(0, 1, n_docs) * sd_doc)[doc] + rng.normal(0, 0.5, n_q)[q])
            loss, r = p3_given(p2, g0 + delta * (z - 0.5), loss0)
            h2 = rng.random(len(p2)) < p2
            h3 = np.where(h2, rng.random(len(p2)) >= loss, rng.random(len(p2)) < r)
            d = h3.astype(float) - h2.astype(float)
            V = rng.choice([-1.0, 1.0], size=(n_boot, n_docs))
            dq, xq_, Zq, wq, gq = collapse_questions(d, x, Z, w, doc, q)  # identical estimates, faster
            p_sup, _, t1 = test(dq, xq_, Zq, wq, gq, 0.0, True, V)
            p_fal, _, t2 = test(dq, xq_, Zq, wq, gq, SESOI / span, False, V)
            undef += not (np.isfinite(t1) and np.isfinite(t2))
            for al in ALPHAS:
                cnt[al][0] += p_sup < al
            cnt[ALPHAS[0]][1] += p_fal < 0.05
            outc[decide(p_sup, p_fal, ALPHAS[1], 0.05)] += 1
        f = lambda v: f"{v / n_sims:.3f}"
        L.append(f"| {delta:.2f} | {f(cnt[ALPHAS[0]][0])} | {f(cnt[ALPHAS[1]][0])} | {f(cnt[ALPHAS[0]][1])} | "
                 + " | ".join(f(outc[k]) for k in OUTCOMES) + f" | {undef} |")
        print(L[-1], flush=True)
    open(os.path.join(run_dir, f"size_check_covariates_{method}_{ref}.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
