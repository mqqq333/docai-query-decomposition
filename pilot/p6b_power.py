"""Pilot step 6b: power simulation for H1 / H1b / H3(a) (theory.md v0.3). CPU only.

Inputs (from p6a): practice P1/P2 page hits (base rates, doc heterogeneity, discordance) and the
real confirmatory design (questions, documents, evidence-page counts, dispersion X terciles).
No confirmatory outcomes are used.

Estimator (simplified, unadjusted version of the pre-registered one):
  DiD = mean(hit3 - hit2 | X top tercile) - mean(hit3 - hit2 | X bottom tercile), page level,
  95% one-sided bounds from a document-cluster bootstrap.
  support  = lower bound > 0 ; falsified = upper bound < SESOI ; otherwise inconclusive.
H1b has the same structure (P3 vs P2m) and is reported with H1.
H3(a): recovery rate on P2-missed pages, top vs bottom Delta-sim tercile (tercile assigned at random,
because Delta-sim needs sub-queries that do not exist yet).

Usage: python p6b_power.py RUN_DIR [N_SIMS] [N_BOOT]
"""
import json
import os
import sys
from collections import defaultdict

import numpy as np

SESOI = 0.05


def logit(p):
    return np.log(p / (1 - p))


def expit(x):
    return 1 / (1 + np.exp(-x))


def practice_params(hits):
    by_page = defaultdict(dict)
    for h in hits:
        if h["n_ev"] >= 2:
            by_page[(h["doc_id"], h["question"], h["page"])][h["pipeline"]] = h["hit"]
    pairs = [(v["P1"], v["P2"], k[0]) for k, v in by_page.items() if "P1" in v and "P2" in v]
    h1 = np.array([a for a, _, _ in pairs]); h2 = np.array([b for _, b, _ in pairs])
    docs = np.array([d for _, _, d in pairs])
    p2 = h2.mean()
    # between-document SD of P2 hit rate on the logit scale (method of moments)
    rates, ns = [], []
    for d in np.unique(docs):
        m = docs == d
        rates.append(h2[m].mean()); ns.append(m.sum())
    rates, ns = np.array(rates), np.array(ns)
    var_between = max(0.0, rates.var() - np.mean(p2 * (1 - p2) / ns))
    sd_logit = np.sqrt(var_between) / (p2 * (1 - p2))
    loss = float(np.mean(h1[h2 == 1] == 0)) if (h2 == 1).any() else 0.05  # discordance proxy
    return {"n_pages": len(pairs), "n_docs": len(rates), "p1": float(h1.mean()), "p2": float(p2),
            "sd_doc_logit": float(sd_logit), "loss_proxy": loss}


def design(rows):
    x = np.array([r["X_e5"] for r in rows])
    t = np.digitize(x, np.quantile(x, [1 / 3, 2 / 3]))  # 0 low, 1 mid, 2 high
    doc_ids = sorted({r["doc_id"] for r in rows})
    di = {d: i for i, d in enumerate(doc_ids)}
    page_doc, page_t, page_q = [], [], []
    for qi, r in enumerate(rows):
        for _ in range(r["n_ev"]):
            page_doc.append(di[r["doc_id"]]); page_t.append(t[qi]); page_q.append(qi)
    return np.array(page_doc), np.array(page_t), np.array(page_q), len(doc_ids), len(rows)


def boot_bounds(doc, diff, mask_hi, mask_lo, n_docs, n_boot, rng):
    """One-sided 95% bounds of mean(diff|hi) - mean(diff|lo) under document-cluster bootstrap."""
    S_hi = np.bincount(doc[mask_hi], diff[mask_hi], n_docs); N_hi = np.bincount(doc[mask_hi], None, n_docs)
    S_lo = np.bincount(doc[mask_lo], diff[mask_lo], n_docs); N_lo = np.bincount(doc[mask_lo], None, n_docs)
    W = rng.multinomial(n_docs, np.full(n_docs, 1 / n_docs), size=n_boot)
    with np.errstate(invalid="ignore", divide="ignore"):
        est = W @ S_hi / (W @ N_hi) - W @ S_lo / (W @ N_lo)
    est = est[np.isfinite(est)]
    return np.quantile(est, 0.05), np.quantile(est, 0.95)


def simulate_h1(par, des, delta, slope, sd_q, n_sims, n_boot, rng, rep=1):
    doc, t, q, n_docs, n_q = des
    if rep > 1:  # hypothetical larger dataset: replicate the design with new doc/question ids
        doc = np.concatenate([doc + k * n_docs for k in range(rep)])
        q = np.concatenate([q + k * n_q for k in range(rep)])
        t = np.tile(t, rep); n_docs *= rep; n_q *= rep
    a = logit(par["p2"]); out = []
    for _ in range(n_sims):
        u_d = rng.normal(0, par["sd_doc_logit"], n_docs)[doc]
        u_q = rng.normal(0, sd_q, n_q)[q]
        p2 = expit(a + u_d + u_q + slope * (t - 1))
        gain = np.where(t == 2, delta, 0.0)  # pure DiD signal: +delta in top tercile only
        # target P3 rate; cap loss per page so p3 is reachable, then E[h3 - h2 | p2] = p3 - p2 exactly
        p3 = np.clip(p2 + gain, 0, 1)
        loss = np.minimum(par["loss_proxy"], (1 - p3) / np.maximum(p2, 1e-6))
        r = np.clip((p3 - p2 * (1 - loss)) / np.maximum(1 - p2, 1e-6), 0, 1)
        h2 = rng.random(len(p2)) < p2
        h3 = np.where(h2, rng.random(len(p2)) >= loss, rng.random(len(p2)) < r)
        diff = h3.astype(float) - h2.astype(float)
        lo, hi = boot_bounds(doc, diff, t == 2, t == 0, n_docs, n_boot, rng)
        out.append("support" if lo > 0 else "falsified" if hi < SESOI else "inconclusive")
    return {k: out.count(k) / n_sims for k in ("support", "falsified", "inconclusive")}


def simulate_h3(par, des, delta, base_r, n_sims, n_boot, rng):
    doc, _, _, n_docs, _ = des
    out = []
    for _ in range(n_sims):
        u = rng.normal(0, par["sd_doc_logit"], n_docs)[doc]
        missed = rng.random(len(doc)) >= expit(logit(par["p2"]) + u)
        d_m = doc[missed]
        t = rng.integers(0, 3, len(d_m))
        rec = rng.random(len(d_m)) < np.where(t == 2, base_r + delta, base_r)
        lo, hi = boot_bounds(d_m, rec.astype(float), t == 2, t == 0, n_docs, n_boot, rng)
        out.append("support" if lo > 0 else "falsified" if hi < SESOI else "inconclusive")
    return {k: out.count(k) / n_sims for k in ("support", "falsified", "inconclusive")}


def main(run_dir, n_sims=500, n_boot=400):
    n_sims, n_boot = int(n_sims), int(n_boot)
    rng = np.random.default_rng(20261201)
    hits = json.load(open(os.path.join(run_dir, "p6a_practice_hits.json"), encoding="utf-8"))
    rows = json.load(open(os.path.join(run_dir, "p6a_confirmatory_X.json"), encoding="utf-8"))
    par = practice_params(hits)
    des = design(rows)
    xe = np.array([r["X_e5"] for r in rows]); xg = np.array([r["X_gte"] for r in rows])
    rel = float(np.corrcoef(xe, xg)[0, 1])
    rk = lambda v: np.argsort(np.argsort(v))
    rel_s = float(np.corrcoef(rk(xe), rk(xg))[0, 1])

    lines = ["# Pilot step 6: power simulation (+ step 4 reliability)\n",
             f"- Practice base rates (pages of >=2-evidence questions): {par}",
             f"- Confirmatory design: {des[4]} questions, {des[3]} docs, {len(des[0])} evidence pages",
             f"- Step 4: X reliability e5 vs gte: Pearson {rel:.3f}, Spearman {rel_s:.3f} (pre-declared threshold 0.7)",
             f"- Sims {n_sims}, bootstrap {n_boot}; SESOI {SESOI}; outcome shares support / falsified / inconclusive\n",
             "## H1 / H1b (DiD of page-hit gain, top vs bottom X tercile)\n",
             "| true DiD | X->P2 slope (logit per tercile) | question SD (logit) | data size | support | falsified | inconclusive |",
             "|---|---|---|---|---|---|---|"]
    for rep in (1, 2):
        for delta in (0.0, 0.05, 0.10):
            for slope in (0.0, -0.5):
                for sd_q in (0.5,):
                    r = simulate_h1(par, des, delta, slope, sd_q, n_sims, n_boot, rng, rep)
                    lines.append(f"| {delta:.2f} | {slope} | {sd_q} | x{rep} | {r['support']:.2f} | "
                                 f"{r['falsified']:.2f} | {r['inconclusive']:.2f} |")
    lines += ["\n## H3(a) (recovery on P2-missed pages, top vs bottom Delta-sim tercile)\n",
              "| true diff | base recovery | support | falsified | inconclusive |", "|---|---|---|---|---|"]
    for delta in (0.0, 0.05, 0.10):
        for base_r in (0.1, 0.2):
            r = simulate_h3(par, des, delta, base_r, n_sims, n_boot, rng)
            lines.append(f"| {delta:.2f} | {base_r} | {r['support']:.2f} | {r['falsified']:.2f} | {r['inconclusive']:.2f} |")
    txt = "\n".join(lines) + "\n"
    open(os.path.join(run_dir, "p6b_power.md"), "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main(*sys.argv[1:])
