"""H3 power / error rates on the v0.4 confirmatory design (theory.md checklist 5b), plus the practice-doc pilot tests.

Data generation per simulation:
  1. P2 page hits as in size_check.py (dataset-specific P2 rate, doc SD); H3 uses only P2-missed pages.
  2. Each confirmatory doc is assigned a random practice doc of the same dataset (h3_pilot.json, rep 0); each of
     its missed pages draws (dsim_sub, dsim_para, sim_orig) from that practice doc's missed pages
     (keeps between-doc variation).
  3. Recovery P(P3 hit | P2 miss) = clip(base_ds + delta * (z - 0.5), 0, 1) (0 on parse-fallback pages), z = dsim_sub on the pooled pilot
     15-85 pct scale; base_ds = pilot recovery rate. "realized delta" = slope of the true probabilities on
     dsim_sub x span (clipping shrinks it).
  4. H3(b): dsim_sub - dsim_para (0 on fallback pages) shifted on non-fallback pages so that its mean is 0 (null),
     +shift_sd x pooled SD (alt), or left as
     observed in the pilot ("obs").
Tests (theory.md v0.4): (a) wcr(rec ~ dsim_sub | 1, sim_orig, log n_ev, has_table, log doc pages, dataset),
weights 1/n_ev, cluster = doc, effect = slope x (dsim_sub 85th - 15th pct over missed pages);
(b) wcr_mean of the paired difference. H3 support = (a) and (b) p_sup < alpha; H3 falsified = (a) p_fal < .025
or (b) lower-tail p < .025.
Usage: python h3_power.py RUN_DIR LDU_META_JSONL [N_SIMS] [N_BOOT] [KIND_A] [PILOT_JSON] [KIND_B]
  KIND_A / KIND_B: wild weights (rademacher | mammen) for H3(a) / H3(b), default rademacher;
  PILOT_JSON: h3_pilot.json (raw cosine, secondary) or h3_pilot_rel.json (document-relative, primary); The DGP delta is rescaled so that the realized delta equals the nominal one (clipping).
  RUN_DIR as size_check.py plus h3_pilot.json.
"""
import csv
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pilot"))
from p6b_power import SESOI, expit, logit, practice_params  # noqa: E402
from p6c_power_continuous import page_design  # noqa: E402
from p6g_power_final import rep0_stats  # noqa: E402
from wcr_analysis import wcr, wcr_mean, weights  # noqa: E402

DS = ("MMLongBench-Doc", "LongDocURL")
ALPHAS = (0.05, 0.05 / 3)
A_FAL = 0.025
SCENARIOS = [(0.0, "null", 0), (0.0, "obs", 0), (SESOI, "obs", 0), (SESOI, "alt", 0.25), (SESOI, "alt", 0.5),
             (0.10, "alt", 0.25)]


def compact(g):
    return np.unique(g, return_inverse=True)[1]


def pilot_tests(rows, B=9999, seed=0):
    """Pre-registered H3 tests on the practice docs (no has_table / doc pages in the pilot rows)."""
    f = lambda k: np.array([r[k] for r in rows], float)
    rec, ds_, dp, so, ne = f("rec_P3"), f("dsim_sub"), f("dsim_para"), f("sim_orig"), f("n_ev")
    g = compact(np.array([r["dataset"] + "/" + r["doc_id"] for r in rows]))
    Z = np.column_stack([np.ones(len(rows)), so, np.log(ne), [r["dataset"] == DS[1] for r in rows]]).astype(float)
    w = 1 / ne
    V = np.random.default_rng(seed).choice([-1.0, 1.0], size=(B, g.max() + 1))
    span = np.subtract(*np.quantile(ds_, [0.85, 0.15]))
    pa, beta, _ = wcr(rec, ds_, Z, w, g, 0.0, True, V)
    pf, _, _ = wcr(rec, ds_, Z, w, g, SESOI / span, False, V)
    pb, mb, _ = wcr_mean(ds_ - dp, w, g, 0.0, True, V)
    pbl, _, _ = wcr_mean(ds_ - dp, w, g, 0.0, False, V)
    return {"n": len(rows), "docs": int(g.max() + 1), "effect_a": beta * span, "p_sup_a": pa, "p_fal_a": pf,
            "mean_b": mb, "p_sup_b": pb, "p_fal_b": pbl}


def main(run_dir, ldu_meta, n_sims=1000, n_boot=399, kind_a="rademacher", pilot_file="h3_pilot.json", kind_b="rademacher"):
    n_sims, n_boot = int(n_sims), int(n_boot)
    if kind_a not in ("rademacher", "mammen") or kind_b not in ("rademacher", "mammen"):
        raise SystemExit(f"h3_power: unknown weight kind {kind_a!r} / {kind_b!r}")
    J = lambda *p: json.load(open(os.path.join(run_dir, *p), encoding="utf-8"))
    prac = set(J("ldu_split.json")["practice_docs"])
    mm_rows = J("p35_confirmatory_Xfull.json")
    for r in mm_rows:
        r["dataset"] = DS[0]
    rows = mm_rows + [r for r in J("ldu_X.json") if r["doc_id"] not in prac]
    pages = {r["doc_id"]: int(r["pages"]) for r in csv.DictReader(open(os.path.join(run_dir, "p2_docs.csv"), encoding="utf-8"))}
    for line in open(ldu_meta, encoding="utf-8"):
        if line.strip():
            m = json.loads(line)
            pages["LDU_" + m["doc_no"]] = int(m["total_pages"])
    doc, x, q, n_docs, n_q, _, ne = page_design(rows)
    qrow = [rows[i] for i in q]
    ds = np.array([r["dataset"] for r in qrow])
    is_ldu = ds == DS[1]
    Zc = np.column_stack([np.ones(len(x)), np.log(ne), [float(r["has_table"]) for r in qrow],
                          np.log([pages[r["doc_id"]] for r in qrow]), is_ldu.astype(float)])
    mm = rep0_stats(J("pagerrf2", "p35_practice_hits.json"))
    mm["sd"] = practice_params(J("p6a_practice_hits.json"))["sd_doc_logit"]
    pars = {DS[0]: mm, DS[1]: rep0_stats(J("ldu_practice", "ldu_practice_hits.json")["hits"])}
    a = np.array([logit(pars[d]["p2"]) for d in ds])
    doc_ds = dict(zip(doc, ds))
    sd_doc = np.array([pars[doc_ds[i]]["sd"] for i in range(n_docs)])

    pil = [r for r in J(pilot_file) if r["n_ev"] >= 2]   # confirmatory design has n_ev >= 2 only
    P = {}
    for d in DS:
        rr = sorted((r for r in pil if r["dataset"] == d), key=lambda r: r["doc_id"])
        ids = [r["doc_id"] for r in rr]
        u, start, size = np.unique(ids, return_index=True, return_counts=True)
        v = lambda k: np.array([r[k] for r in rr], float)
        diff = v("dsim_sub") - v("dsim_para")
        nf = 1.0 - v("fallback")          # parse-fallback pages: P3 = P2m = P2 -> never recovered, diff 0
        if not nf.any():
            raise SystemExit(f"h3_power: all pilot missed pages of {d} are parse fallbacks; cannot calibrate")
        per_doc = lambda a_: np.mean([a_[s:s + n].mean() for s, n in zip(start, size)])  # E[.] under the draw
        P[d] = {"start": start, "size": size, "sub": v("dsim_sub"), "para": v("dsim_para"), "orig": v("sim_orig"),
                "nf": nf, "base": v("rec_P3")[nf == 1].mean(), "docs": len(u),
                "mdiff": per_doc(diff), "pnf": per_doc(nf)}

    def draw(rng):
        """One design draw: P2-missed pages and their pilot (dsim_sub, dsim_para, sim_orig, base recovery)."""
        p2 = expit(a + (rng.normal(0, 1, n_docs) * sd_doc)[doc] + rng.normal(0, 0.5, n_q)[q])
        m = rng.random(len(p2)) >= p2
        dm, dsm = doc[m], ds[m]
        out = {k: np.empty(m.sum()) for k in ("sub", "para", "orig", "nf", "base", "mdiff", "pnf")}
        for d in DS:
            k = dsm == d
            pd = rng.integers(0, P[d]["docs"], n_docs)[dm[k]]
            ri = P[d]["start"][pd] + (rng.random(k.sum()) * P[d]["size"][pd]).astype(int)
            for f in ("sub", "para", "orig", "nf"):
                out[f][k] = P[d][f][ri]
            for f in ("base", "mdiff", "pnf"):
                out[f][k] = P[d][f]
        return m, out

    rng = np.random.default_rng(20261205)
    # DGP scale: 15/85 pct of dsim_sub under the same draw (doc-level resampling reweights pilot rows)
    q15, q85 = np.quantile(np.concatenate([draw(rng)[1]["sub"] for _ in range(50)]), [0.15, 0.85])
    sd_diff = np.concatenate([P[d]["sub"] - P[d]["para"] for d in DS]).std()
    pt = pilot_tests(pil)

    def realized(delta_dgp, n=60):
        """Mean slope of the true recovery probabilities on dsim_sub (same Z, weights) x sample span."""
        r = []
        for _ in range(n):
            m, o = draw(rng)
            prob = o["nf"] * np.clip(o["base"] + delta_dgp * ((o["sub"] - q15) / (q85 - q15) - 0.5), 0, 1)
            w = 1 / ne[m]
            Zx = np.column_stack([o["sub"], Zc[m], o["orig"]])
            span = np.subtract(*np.quantile(o["sub"], [0.85, 0.15]))
            r.append(np.linalg.lstsq(Zx * np.sqrt(w)[:, None], prob * np.sqrt(w), rcond=None)[0][0] * span)
        return float(np.mean(r))

    # solve realized(delta_dgp) = target for every target incl. 0 (fallback pages: sub 0, never recovered ->
    # a small slope even at delta_dgp = 0): secant iterations, slope updated from successive evaluations
    pts = [(0.0, realized(0.0)), (0.05, realized(0.05))]
    dgp, calib_note = {}, []
    for dl in sorted({sc[0] for sc in SCENARIOS}):
        (d0, f0), (d1, f1) = pts
        for _ in range(8):
            d = d1 + (dl - f1) * (d1 - d0) / (f1 - f0)
            f = realized(d)
            d0, f0, d1, f1 = d1, f1, d, f
            if abs(dl - f) < 0.001:
                break
        dgp[dl] = d                                   # residual below is measured at exactly this d
        ok = "" if abs(dl - f) < 0.001 else " NOT WITHIN TOLERANCE"
        calib_note.append(f"{dl:.2f} -> DGP {d:.4f} (calibration residual {dl - f:+.4f}{ok})")
    L = [f"# H3 power on the v0.4 confirmatory design (checklist 5b); pilot measure file {pilot_file}\n",
         f"- Pilot (practice docs, rep 0, n_ev >= 2): " + "; ".join(
             f"{d}: {len(P[d]['sub'])} missed pages / {P[d]['docs']} docs, recovery (non-fallback) {P[d]['base']:.3f}, fallback {int((1 - P[d]['nf']).sum())}, "
             f"mean(dsim_sub - dsim_para) {P[d]['mdiff']:+.4f}" for d in DS),
         "- DGP delta calibration (target -> DGP value): " + "; ".join(calib_note),
         f"- dsim_sub 15/85 pct under the resampling draw {q15:+.4f} / {q85:+.4f}; SD of the paired difference {sd_diff:.4f}",
         f"- Pilot tests (B = 9999; Z without has_table / doc pages): (a) effect {pt['effect_a']:+.3f}, p_sup "
         f"{pt['p_sup_a']:.3f}, p_fal {pt['p_fal_a']:.3f}; (b) mean {pt['mean_b']:+.4f}, p_sup {pt['p_sup_b']:.3f}, "
         f"lower-tail p {pt['p_fal_b']:.3f} ({pt['n']} pages / {pt['docs']} docs)",
         f"- Design: {n_q} questions / {n_docs} docs / {len(x)} evidence pages; {n_sims} sims x {n_boot} wild bootstrap "
         f"draws ((a): {kind_a}, (b): {kind_b}); SESOI {SESOI}; support at alpha .05 and Holm worst case .0167; falsification (a) or (b) at {A_FAL}\n",
         "| delta (a) | (b) scenario | realized delta | missed pages | (a) sup .05 | (b) sup .05 | H3 sup .05 | "
         "H3 sup Holm | (a) fal | (b) fal | H3 fal |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for delta, bmode, shift_sd in SCENARIOS:
        c = {k: 0 for k in ("a05", "b05", "h05", "hH", "af", "bf", "hf")}
        real, nmiss = [], []
        for _ in range(n_sims):
            m, o = draw(rng)
            dm, sub, orig, base = doc[m], o["sub"], o["orig"], o["base"]
            # shift non-fallback pages only, so that E[diff] = 0 (null) or +shift_sd * SD (alt); fallback diff stays 0
            target = {"null": 0.0, "obs": None, "alt": shift_sd * sd_diff}[bmode]
            shift = 0.0 if target is None else (target - o["mdiff"]) / o["pnf"]
            para = o["para"] - shift * o["nf"]
            prob = o["nf"] * np.clip(base + dgp[delta] * ((sub - q15) / (q85 - q15) - 0.5), 0, 1)
            rec = (rng.random(len(prob)) < prob).astype(float)
            g, w = compact(dm), 1 / ne[m]
            Z = np.column_stack([Zc[m], orig])
            span = np.subtract(*np.quantile(sub, [0.85, 0.15]))
            V = rng.choice([-1.0, 1.0], size=(n_boot, g.max() + 1))
            Va = V if kind_a == "rademacher" else weights(rng, n_boot, g.max() + 1, kind_a)
            pa, _, _ = wcr(rec, sub, Z, w, g, 0.0, True, Va)
            pfa, _, _ = wcr(rec, sub, Z, w, g, SESOI / span, False, Va)
            Vb = V if kind_b == "rademacher" else weights(rng, n_boot, g.max() + 1, kind_b)
            pb, _, _ = wcr_mean(sub - para, w, g, 0.0, True, Vb)
            pfb, _, _ = wcr_mean(sub - para, w, g, 0.0, False, Vb)
            Zx = np.column_stack([sub, Z])
            real.append(np.linalg.lstsq(Zx * np.sqrt(w)[:, None], prob * np.sqrt(w), rcond=None)[0][0] * span)
            nmiss.append(m.sum())
            c["a05"] += pa < 0.05; c["b05"] += pb < 0.05; c["h05"] += max(pa, pb) < 0.05
            c["hH"] += max(pa, pb) < ALPHAS[1]; c["af"] += pfa < A_FAL; c["bf"] += pfb < A_FAL
            c["hf"] += (pfa < A_FAL) or (pfb < A_FAL)
        bl = bmode if bmode != "alt" else f"alt +{shift_sd} SD"
        f = lambda k: f"{c[k] / n_sims:.3f}"
        L.append(f"| {delta:.2f} | {bl} | {np.mean(real):.3f} | {np.mean(nmiss):.0f} | {f('a05')} | {f('b05')} | "
                 f"{f('h05')} | {f('hH')} | {f('af')} | {f('bf')} | {f('hf')} |")
        print(L[-1], flush=True)
    open(os.path.join(run_dir, f"h3_power_{kind_a}" + ("" if kind_b == "rademacher" else f"_b{kind_b}") + ("_rel" if "rel" in pilot_file else "") + ".md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
