"""Pilot step 6f: WCR-t power on the real combined design MMLongBench-Doc + LongDocURL (exploratory scope check).

Same data-generating model, estimator and tests as p6e (loss / base gain re-measured with page-level RRF:
0.198 / -0.071 on >=2-page practice questions (rep 0)). The design (documents, questions,
pages, X, n_ev) is the union of the kept confirmatory MMLongBench-Doc questions and the kept LongDocURL
questions; documents are distinct clusters. X85/X15 are pooled percentiles. Baseline P2 and document SD for
LongDocURL are assumed equal to MMLongBench-Doc practice values (no LongDocURL retrieval run yet).
Also reports the sensitivity subset n_ev <= 5.

Usage: python p6f_power_combined.py RUN_DIR LDU_X_JSON [N_SIMS] [N_BOOT]
"""
import json
import os
import sys

import numpy as np

from p6b_power import SESOI, practice_params
from p6c_power_continuous import page_design
from p6e_power_wcr import ALPHAS, simulate


def describe(name, rows):
    if not rows:
        return f"| {name} | 0 | 0 | 0 | - | - | - | - |"
    x = np.array([r["X_e5"] for r in rows])
    ne = np.array([r["n_ev"] for r in rows])
    return (f"| {name} | {len(rows)} | {len({r['doc_id'] for r in rows})} | {ne.sum()} | "
            f"{np.quantile(x, .15):.3f} | {np.median(x):.3f} | {np.quantile(x, .85):.3f} | {np.mean(ne > 5):.3f} |")


def main(run_dir, ldu_json, n_sims=1000, n_boot=399):
    n_sims, n_boot = int(n_sims), int(n_boot)
    rng = np.random.default_rng(20261202)
    par = practice_params(json.load(open(os.path.join(run_dir, "p6a_practice_hits.json"), encoding="utf-8")))
    mm = json.load(open(os.path.join(run_dir, "p35_confirmatory_Xfull.json"), encoding="utf-8"))
    ldu = json.load(open(ldu_json, encoding="utf-8"))
    assert not {r["doc_id"] for r in mm} & {r["doc_id"] for r in ldu}
    both = mm + ldu
    L = ["# Pilot step 6f: WCR-t power on the combined design (MMLongBench-Doc + LongDocURL)\n",
         f"- p2 {par['p2']:.3f}, doc SD {par['sd_doc_logit']:.2f} logit (MMLongBench-Doc practice; assumed for both)",
         f"- {n_sims} sims x {n_boot} Rademacher draws; delta = true contrast 85th vs 15th pct of pooled X; SESOI {SESOI}\n",
         "| design | questions | docs | pages | X15 | X median | X85 | share n_ev>5 |", "|---|---|---|---|---|---|---|---|",
         describe("MMLongBench-Doc", mm), describe("LongDocURL", ldu), describe("combined", both),
         describe("combined, n_ev<=5", [r for r in both if r["n_ev"] <= 5]), "",
         "| design | weighting | delta | support a=.05 | falsified a=.05 | support Holm | falsified Holm |",
         "|---|---|---|---|---|---|---|"]
    designs = (("combined", both, True), ("combined", both, False),
               ("combined n_ev<=5", [r for r in both if r["n_ev"] <= 5], True))
    for name, rows, weighted in designs:
        des = page_design(rows)
        for delta in (0.0, SESOI, 0.10, 0.15):
            r = simulate(par, des, delta, n_sims, n_boot, rng, 1, weighted)
            a, h = r[ALPHAS[0]], r[ALPHAS[1]]
            L.append(f"| {name} | {'1/n_ev' if weighted else 'none'} | {delta:.2f} | {a['support']:.3f} | "
                     f"{a['falsified']:.3f} | {h['support']:.3f} | {h['falsified']:.3f} |")
            print(L[-1], flush=True)
    open(os.path.join(run_dir, "p6f_power_combined.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
