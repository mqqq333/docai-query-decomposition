"""SUPERSEDED by scripts/size_check.py (code review 2026-12-01): the bootstrap here refits only a global
intercept on pre-demeaned data, so dataset fixed effects are not re-estimated in each draw, and p6e_power_wcr.wcr_pvalue
returns k/B instead of (k+1)/(B+1). Kept unchanged so that p6g_power_final.md stays reproducible; do not reuse.

Pilot step 6g: WCR-t power on the final confirmatory design with dataset-specific pilot parameters.

Design: MMLongBench-Doc confirmatory (136 q) + LongDocURL confirmatory docs only (practice docs from
ldu_split.json removed). Parameters per dataset, measured on its own practice docs (rep 0, >=2 evidence pages):
  P2 hit rate, between-doc SD (logit, method of moments), loss P(P3 miss | P2 hit), mean P3 - P2.
Estimator: as p6e, plus dataset fixed effects (x and d demeaned within dataset with the 1/n_ev weights,
Frisch-Waugh); contrast = slope x pooled (X85 - X15). Size is re-checked at delta = 0.

Usage: python p6g_power_final.py RUN_DIR [N_SIMS] [N_BOOT]
  RUN_DIR needs p6a_practice_hits.json, p35_confirmatory_Xfull.json, ldu_X.json, ldu_split.json,
  pagerrf2/p35_practice_hits.json, ldu_practice/ldu_practice_hits.json
"""
import json
import os
import sys
from collections import defaultdict

import numpy as np

from p6b_power import SESOI, expit, logit, practice_params
from p6c_power_continuous import p3_given, page_design
from p6e_power_wcr import ALPHAS, wcr_pvalue


def rep0_stats(hits, doc_key="doc_id", ref="P2"):
    """Reference (P2 or P2m) rate, between-doc SD (logit), loss, mean P3-ref from rep-0 page hits (n_ev >= 2)."""
    by = defaultdict(dict)
    for h in hits:
        if h["rep"] == 0 and h["n_ev"] >= 2:
            by[(h[doc_key], h["qi"], h["page"])][h["pipeline"]] = h["hit"]
    keys = list(by)
    p2 = np.array([by[k][ref] for k in keys]); p3 = np.array([by[k]["P3"] for k in keys])
    docs = np.array([k[0] for k in keys])
    m = p2.mean()
    rates = np.array([p2[docs == d].mean() for d in np.unique(docs)])
    ns = np.array([(docs == d).sum() for d in np.unique(docs)])
    var_b = max(0.0, rates.var() - np.mean(m * (1 - m) / ns))
    return {"p2": float(m), "sd": float(np.sqrt(var_b) / (m * (1 - m))), "loss": float(np.mean(p3[p2 == 1] == 0)),
            "gain": float(p3.mean() - m), "pages": len(keys), "docs": len(ns)}


def demean(v, grp, w):
    out = v.astype(float).copy()
    for g in np.unique(grp):
        m = grp == g
        out[m] -= (w[m] * v[m]).sum() / w[m].sum()
    return out


def simulate(rows, pars, delta, n_sims, n_boot, rng, weighted=True, sd_q=0.5):
    doc, x, q, n_docs, n_q, xq_all, ne = page_design(rows)
    ds_q = np.array([r.get("dataset", "MMLongBench-Doc") for r in rows])
    ds = ds_q[q]
    q15, q85 = np.quantile(xq_all, [0.15, 0.85])
    span = q85 - q15
    w = 1.0 / ne if weighted else np.ones(len(x))
    z = (x - q15) / span
    a = np.array([logit(pars[d]["p2"]) for d in ds]); sd = np.array([pars[d]["sd"] for d in ds])
    loss0 = np.array([pars[d]["loss"] for d in ds]); g0 = np.array([pars[d]["gain"] for d in ds])
    doc_ds = {}
    for di, d in zip(doc, ds):
        doc_ds[di] = d
    sd_doc = np.array([pars[doc_ds[i]]["sd"] for i in range(n_docs)])
    xt = demean(x, ds, w)
    out = {al: {"support": 0, "falsified": 0} for al in ALPHAS}
    for _ in range(n_sims):
        p2 = expit(a + (rng.normal(0, 1, n_docs) * sd_doc)[doc] + rng.normal(0, sd_q, n_q)[q])
        loss, r = p3_given(p2, g0 + delta * (z - 0.5), loss0)
        h2 = rng.random(len(p2)) < p2
        h3 = np.where(h2, rng.random(len(p2)) >= loss, rng.random(len(p2)) < r)
        y = demean(h3.astype(float) - h2.astype(float), ds, w)
        V = rng.choice([-1.0, 1.0], size=(n_boot, n_docs))
        p_sup = wcr_pvalue(doc, xt, y, w, n_docs, 0.0, True, V)
        p_fal = wcr_pvalue(doc, xt, y, w, n_docs, SESOI / span, False, V)
        for al in ALPHAS:
            out[al]["support"] += p_sup < al
            out[al]["falsified"] += p_fal < al
    return {al: {k: v / n_sims for k, v in d.items()} for al, d in out.items()}


def main(run_dir, n_sims=1000, n_boot=399):
    n_sims, n_boot = int(n_sims), int(n_boot)
    rng = np.random.default_rng(20261203)
    J = lambda *p: json.load(open(os.path.join(run_dir, *p), encoding="utf-8"))
    mm_rows = J("p35_confirmatory_Xfull.json")
    split = J("ldu_split.json")
    prac = set(split["practice_docs"])
    ldu_rows = [r for r in J("ldu_X.json") if r["doc_id"] not in prac]
    assert {r["doc_id"] for r in ldu_rows} == set(split["confirmatory_docs"])
    mm = rep0_stats(J("pagerrf2", "p35_practice_hits.json"))
    mm["sd"] = practice_params(J("p6a_practice_hits.json"))["sd_doc_logit"]  # same estimate as p6e
    ldu = rep0_stats(J("ldu_practice", "ldu_practice_hits.json")["hits"])
    pars = {"MMLongBench-Doc": mm, "LongDocURL": ldu}
    L = ["# Pilot step 6g: WCR-t power, final confirmatory design, dataset-specific parameters\n",
         "| dataset | practice pages / docs | P2 | doc SD (logit) | loss | mean P3 - P2 | confirmatory q / docs |",
         "|---|---|---|---|---|---|---|"]
    for name, p, rows in (("MMLongBench-Doc", mm, mm_rows), ("LongDocURL", ldu, ldu_rows)):
        L.append(f"| {name} | {p['pages']} / {p['docs']} | {p['p2']:.3f} | {p['sd']:.2f} | {p['loss']:.3f} | "
                 f"{p['gain']:+.3f} | {len(rows)} / {len({r['doc_id'] for r in rows})} |")
    L += ["", f"- {n_sims} sims x {n_boot} Rademacher draws; dataset fixed effects; delta = true contrast "
          f"85th vs 15th pct of pooled X; SESOI {SESOI}; MMLongBench-Doc doc SD from the P1/P2 practice run (p6a)\n",
          "| design | weighting | delta | support a=.05 | falsified a=.05 | support Holm | falsified Holm |",
          "|---|---|---|---|---|---|---|"]
    both = mm_rows + ldu_rows
    for name, rows, weighted in (("combined", both, True), ("combined", both, False),
                                 ("combined n_ev<=5", [r for r in both if r["n_ev"] <= 5], True),
                                 ("LongDocURL only", ldu_rows, True)):
        for delta in (0.0, SESOI, 0.10):
            r = simulate(rows, pars, delta, n_sims, n_boot, rng, weighted)
            a_, h = r[ALPHAS[0]], r[ALPHAS[1]]
            L.append(f"| {name} | {'1/n_ev' if weighted else 'none'} | {delta:.2f} | {a_['support']:.3f} | "
                     f"{a_['falsified']:.3f} | {h['support']:.3f} | {h['falsified']:.3f} |")
            print(L[-1], flush=True)
    open(os.path.join(run_dir, "p6g_power_final.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
