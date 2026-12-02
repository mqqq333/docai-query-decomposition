"""SUPERSEDED by scripts/wcr_analysis.py (code review 2026-12-01): wcr_pvalue returns k/B, not the pre-registered
(k+1)/(B+1). Kept unchanged so that p6e_power_wcr.md stays reproducible; do not reuse.

Pilot step 6e: power and size with a restricted wild cluster bootstrap-t (WCR-t), adviser 2026-12-01.

Replaces the percentile cluster bootstrap (null false-positive 0.09 with 1/n_ev weights).
Estimator (linear-probability approximation of the pre-registered logistic model):
  weighted OLS of page-level diff = hit3 - hit2 on X; contrast = slope x (X85 - X15).
Tests, Rademacher weights per document, CR1 cluster-robust t:
  support:   H0 slope <= 0            (restricted fit with slope 0),          reject if p < alpha
  falsified: H0 slope >= SESOI / span (restricted fit with slope SESOI/span), reject if p < alpha
Data-generating model as in p6c (gain linear in X, loss capped so P(h3) is exact).

Usage: python p6e_power_wcr.py RUN_DIR [N_SIMS] [N_BOOT]
"""
import json
import os
import sys

import numpy as np

from p6b_power import SESOI, expit, logit, practice_params
from p6c_power_continuous import p3_given, page_design

LOSS, BASE_GAIN = 0.20, -0.07  # pilot steps 3-5, page-level RRF with chunk-rank ties (runs/pilot_pagerrf2, rep 0, n_ev>=2)
ALPHAS = (0.05, 0.05 / 3)


def wcr_pvalue(g, x, y, w, n_g, b0, upper, V, return_t=False):
    """One-sided WCR-t p-value for H0: slope = b0. upper=True tests slope > b0. V: (B, n_g) Rademacher."""
    agg = lambda v: np.bincount(g, v, n_g)
    sw = w.sum()
    xc = x - (w * x).sum() / sw
    sxx = (w * xc * xc).sum()
    R, T = agg(w * xc), agg(w * xc * xc)
    cf = n_g / (n_g - 1)

    def t_stats(P, Q, E, ybar0, vmat):
        beta = b0 + (vmat @ Q) / sxx
        ybar = ybar0 + (vmat @ E) / sw
        s = P + vmat * Q - ybar[:, None] * R - beta[:, None] * T
        return (beta - b0) / (np.sqrt(cf * (s * s).sum(1)) / sxx)

    a_r = (w * (y - b0 * x)).sum() / sw
    yr = a_r + b0 * x
    e = y - yr
    P, Q, E = agg(w * xc * yr), agg(w * xc * e), agg(w * e)
    ybar0 = (w * yr).sum() / sw
    with np.errstate(invalid="ignore", divide="ignore"):
        t_obs = t_stats(P, Q, E, ybar0, np.ones((1, n_g)))[0]
        t_b = t_stats(P, Q, E, ybar0, V)
    if return_t:
        return t_obs, t_b
    if not np.isfinite(t_obs):  # zero cluster-robust SE: test undefined, never reject
        return 1.0
    return np.mean(t_b >= t_obs) if upper else np.mean(t_b <= t_obs)


def simulate(par, des, delta, n_sims, n_boot, rng, rep=1, weighted=True, sd_q=0.5):
    doc, x, q, n_docs, n_q, xq_all, ne = des
    q15, q85 = np.quantile(xq_all, [0.15, 0.85])
    span = q85 - q15
    if rep > 1:
        doc = np.concatenate([doc + k * n_docs for k in range(rep)])
        q = np.concatenate([q + k * n_q for k in range(rep)])
        x = np.tile(x, rep); ne = np.tile(ne, rep); n_docs *= rep; n_q *= rep
    w = 1.0 / ne if weighted else np.ones(len(x))
    z = (x - q15) / span
    a = logit(par["p2"])
    out = {al: {"support": 0, "falsified": 0} for al in ALPHAS}
    for _ in range(n_sims):
        p2 = expit(a + rng.normal(0, par["sd_doc_logit"], n_docs)[doc] + rng.normal(0, sd_q, n_q)[q])
        loss, r = p3_given(p2, BASE_GAIN + delta * (z - 0.5), LOSS)
        h2 = rng.random(len(p2)) < p2
        h3 = np.where(h2, rng.random(len(p2)) >= loss, rng.random(len(p2)) < r)
        y = h3.astype(float) - h2.astype(float)
        V = rng.choice([-1.0, 1.0], size=(n_boot, n_docs))
        p_sup = wcr_pvalue(doc, x, y, w, n_docs, 0.0, True, V)
        p_fal = wcr_pvalue(doc, x, y, w, n_docs, SESOI / span, False, V)
        for al in ALPHAS:
            out[al]["support"] += p_sup < al
            out[al]["falsified"] += p_fal < al
    return {al: {k: v / n_sims for k, v in d.items()} for al, d in out.items()}


def main(run_dir, n_sims=1000, n_boot=399):
    n_sims, n_boot = int(n_sims), int(n_boot)
    rng = np.random.default_rng(20261201)
    par = practice_params(json.load(open(os.path.join(run_dir, "p6a_practice_hits.json"), encoding="utf-8")))
    des = page_design(json.load(open(os.path.join(run_dir, "p35_confirmatory_Xfull.json"), encoding="utf-8")))
    L = ["# Pilot step 6e: WCR-t power and size (full-page X, measured loss)\n",
         f"- loss {LOSS}, base gain {BASE_GAIN}, p2 {par['p2']:.3f}, doc SD {par['sd_doc_logit']:.2f} logit; "
         f"{des[4]} questions / {des[3]} docs / {len(des[0])} pages",
         f"- {n_sims} sims x {n_boot} Rademacher draws; delta = true contrast 85th vs 15th pct of X; SESOI {SESOI}",
         "- size checks: support at delta 0 and falsified at delta = SESOI should be <= alpha\n",
         "| weighting | data | delta | support a=.05 | falsified a=.05 | support Holm a=.0167 | falsified Holm |",
         "|---|---|---|---|---|---|---|"]
    for weighted in (True, False):
        for rep in (1, 2):
            for delta in (0.0, SESOI, 0.10, 0.15):
                r = simulate(par, des, delta, n_sims, n_boot, rng, rep, weighted)
                a, h = r[ALPHAS[0]], r[ALPHAS[1]]
                L.append(f"| {'1/n_ev' if weighted else 'none'} | x{rep} | {delta:.2f} | {a['support']:.3f} | "
                         f"{a['falsified']:.3f} | {h['support']:.3f} | {h['falsified']:.3f} |")
                print(L[-1], flush=True)
    open(os.path.join(run_dir, "p6e_power_wcr.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
