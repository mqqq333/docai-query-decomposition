"""Pilot step 6c: power for H1 with continuous X (adviser option B, 2026-12-01). CPU only.

Same inputs as p6b. Data-generating model: the P3-minus-P2 gain is linear in X,
  gain(x) = BASE_GAIN + delta * ((x - q15) / (q85 - q15) - 0.5),
so delta is the true gain difference between the 85th and 15th percentile of X.
Estimators compared on the same simulated data (page level, paired diff = hit3 - hit2):
  tercile:    mean diff (top X tercile) - mean diff (bottom tercile)          [v0.3 estimator]
  continuous: OLS slope of diff on X, times (q85 - q15)                        [proposed for v1]
Both use a document-cluster bootstrap. Decision at one-sided alpha 0.05 and at the Holm worst case
(alpha 0.05/3): support = lower bound > 0, falsified = upper bound < SESOI, else inconclusive.
The OLS contrast is a linear-probability approximation of the pre-registered logistic + marginal
standardization estimator; it is used only to compare efficiency.

Usage: python p6c_power_continuous.py RUN_DIR [N_SIMS] [N_BOOT]
"""
import json
import os
import sys

import numpy as np

from p6b_power import SESOI, expit, logit, practice_params

BASE_GAIN = 0.03
ALPHAS = (0.05, 0.05 / 3)


def page_design(rows):
    x = np.array([r["X_e5"] for r in rows])
    docs = sorted({r["doc_id"] for r in rows})
    di = {d: i for i, d in enumerate(docs)}
    doc, xq, q, ne = [], [], [], []
    for qi, r in enumerate(rows):
        for _ in range(r["n_ev"]):
            doc.append(di[r["doc_id"]]); xq.append(x[qi]); q.append(qi); ne.append(r["n_ev"])
    return np.array(doc), np.array(xq), np.array(q), len(docs), len(rows), x, np.array(ne)


def p3_given(p2, gain, loss0):
    """Return (loss_i, r_i) so that P(h3) = clip(p2 + gain) exactly, with loss as close to loss0 as feasible."""
    p3 = np.clip(p2 + gain, 0, 1)
    lo = np.maximum(0, (p2 - p3) / np.maximum(p2, 1e-6))
    hi = (1 - p3) / np.maximum(p2, 1e-6)
    loss = np.clip(loss0, lo, hi)
    r = np.clip((p3 - p2 * (1 - loss)) / np.maximum(1 - p2, 1e-6), 0, 1)
    return loss, r


def boot_contrasts(doc, x, diff, n_docs, span, terc, W, w=None):
    """Bootstrap draws of (tercile DiD, continuous contrast); w = per-page analysis weight (e.g. 1/n_ev)."""
    w = np.ones(len(x)) if w is None else w
    agg = lambda v: np.bincount(doc, w * v, n_docs)
    N, Sx, Sd, Sxx, Sxd = agg(np.ones(len(x))), agg(x), agg(diff), agg(x * x), agg(x * diff)
    n, sx, sd, sxx, sxd = W @ N, W @ Sx, W @ Sd, W @ Sxx, W @ Sxd
    slope = (sxd - sx * sd / n) / (sxx - sx * sx / n)
    hi, lo = terc == 2, terc == 0
    m = lambda mask: (W @ np.bincount(doc[mask], (w * diff)[mask], n_docs)) / (W @ np.bincount(doc[mask], w[mask], n_docs))
    with np.errstate(invalid="ignore", divide="ignore"):
        return m(hi) - m(lo), slope * span


def decide(draws, alpha):
    draws = draws[np.isfinite(draws)]
    lo, hi = np.quantile(draws, alpha), np.quantile(draws, 1 - alpha)
    return "support" if lo > 0 else "falsified" if hi < SESOI else "inconclusive"


def simulate(par, des, delta, slope_p2, sd_q, n_sims, n_boot, rng, loss0, rep=1, base_gain=BASE_GAIN,
             weighted=False):
    doc, x, q, n_docs, n_q, xq_all, ne = des
    q15, q85 = np.quantile(xq_all, [0.15, 0.85])
    t1, t2 = np.quantile(xq_all, [1 / 3, 2 / 3])
    if rep > 1:
        doc = np.concatenate([doc + k * n_docs for k in range(rep)])
        q = np.concatenate([q + k * n_q for k in range(rep)])
        x = np.tile(x, rep); ne = np.tile(ne, rep); n_docs *= rep; n_q *= rep
    w = 1.0 / ne if weighted else None
    terc = np.digitize(x, [t1, t2])
    z = (x - q15) / (q85 - q15)
    a = logit(par["p2"])
    res = {(e, al): [] for e in ("tercile", "continuous") for al in ALPHAS}
    for _ in range(n_sims):
        p2 = expit(a + rng.normal(0, par["sd_doc_logit"], n_docs)[doc] + rng.normal(0, sd_q, n_q)[q]
                   + slope_p2 * (z - 0.5))
        loss, r = p3_given(p2, base_gain + delta * (z - 0.5), loss0)
        h2 = rng.random(len(p2)) < p2
        h3 = np.where(h2, rng.random(len(p2)) >= loss, rng.random(len(p2)) < r)
        diff = h3.astype(float) - h2.astype(float)
        W = rng.multinomial(n_docs, np.full(n_docs, 1 / n_docs), size=n_boot)
        did, cont = boot_contrasts(doc, x, diff, n_docs, q85 - q15, terc, W, w)
        for al in ALPHAS:
            res[("tercile", al)].append(decide(did, al))
            res[("continuous", al)].append(decide(cont, al))
    return {k: {o: v.count(o) / n_sims for o in ("support", "falsified", "inconclusive")} for k, v in res.items()}


def main(run_dir, n_sims=500, n_boot=1000):
    n_sims, n_boot = int(n_sims), int(n_boot)
    rng = np.random.default_rng(20261201)
    hits = json.load(open(os.path.join(run_dir, "p6a_practice_hits.json"), encoding="utf-8"))
    rows = json.load(open(os.path.join(run_dir, "p6a_confirmatory_X.json"), encoding="utf-8"))
    par = practice_params(hits)
    des = page_design(rows)
    L = ["# Pilot step 6c: continuous-X vs tercile power (H1)\n",
         f"- Base rates from practice: p2 {par['p2']:.3f}, doc SD {par['sd_doc_logit']:.2f} logit; "
         f"design {des[4]} questions / {des[3]} docs / {len(des[0])} pages",
         f"- Gain model: {BASE_GAIN} + delta x (scaled X - 0.5); delta = true contrast 85th vs 15th pct of X",
         f"- Sims {n_sims}, bootstrap {n_boot}; SESOI {SESOI}; question SD 0.5 logit; X->P2 slope 0",
         "- Cells: support / falsified (S/F) at one-sided alpha 0.05, and at Holm worst case alpha 0.0167\n",
         "| loss | data | true delta | tercile a=.05 | continuous a=.05 | tercile a=.0167 | continuous a=.0167 |",
         "|---|---|---|---|---|---|---|"]
    for loss0 in (0.23, 0.10, 0.05):
        for rep in (1, 2):
            for delta in (0.0, 0.05, 0.10):
                r = simulate(par, des, delta, 0.0, 0.5, n_sims, n_boot, rng, loss0, rep)
                cell = lambda e, al: f"{r[(e, al)]['support']:.2f} / {r[(e, al)]['falsified']:.2f}"
                L.append(f"| {loss0} | x{rep} | {delta:.2f} | {cell('tercile', ALPHAS[0])} | "
                         f"{cell('continuous', ALPHAS[0])} | {cell('tercile', ALPHAS[1])} | {cell('continuous', ALPHAS[1])} |")
    txt = "\n".join(L) + "\n"
    open(os.path.join(run_dir, "p6c_power_continuous.md"), "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main(*sys.argv[1:])
