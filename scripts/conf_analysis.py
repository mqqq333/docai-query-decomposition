"""Confirmatory analysis (theory.md v1): H1, H1b, H3 with Holm, four-outcome decisions, pre-registered checks.

H1 / H1b: page d = hit(P3) - hit(P2) / hit(P3) - hit(P2m), rep 0; weighted LPM d ~ X_e5 + Z, weights 1/n_ev,
  Z = [1, log n_ev, has_table, log doc pages, LongDocURL]; collapsed to question means (identical estimates);
  WCR-t (CR1, Rademacher, B = 9999); effect = beta * (X85 - X15), question-level pooled percentiles; SESOI 5 pp.
H3 (primary = document-relative rows, secondary = raw cosine rows) on P2-missed pages, rep 0:
  (a) rec_P3 ~ dsim_sub + [Z, sim_orig], effect span = page-level 85 - 15 pct of dsim_sub; p_fal at SESOI;
  (b) weighted mean of dsim_sub - dsim_para > 0, lower tail for falsification.
Holm over {H1, H1b, H3 = max(p_a, p_b)}; decide() / decide_h3(). Robustness and heterogeneity are reported only.
Usage: python conf_analysis.py CONF_ITEMS CONF_HITS H3_REL H3_REL_UNDEFINED H3_RAW X_NOTABLE OUT_MD  (all JSON except OUT_MD)
"""
import json
import sys
from collections import defaultdict

import numpy as np

from wcr_analysis import collapse_questions, cr1_se, decide, decide_h3, holm, wcr, wcr_mean

B, SEED, SESOI = 9999, 20261202, 0.05
DS = ("MMLongBench-Doc", "LongDocURL")


def compact(g):
    return np.unique(g, return_inverse=True)[1]


def rademacher(G, seed=SEED):
    return np.random.default_rng(seed).choice([-1.0, 1.0], size=(B, G))


def hit_table(items, hits, rep=0):
    """{(qi, page): {pipeline: hit}} at this rep, after checking every hit row against conf_items."""
    by = defaultdict(dict)
    for h in hits:
        it = items[h["qi"]]
        assert (h["question_id"], h["doc_id"], h["n_ev"]) == (it["question_id"], it["doc_id"], it["n_ev"]) \
            and h["page"] in it["evidence_pages"], "hits do not match conf_items"
        if h["rep"] == rep:
            assert h["pipeline"] not in by[(h["qi"], h["page"])], "duplicate hit row"
            by[(h["qi"], h["page"])][h["pipeline"]] = h["hit"]
    return by


def page_rows(items, hits, ref, rep=0, treat="P3"):
    """Rows (qi, page, d = hit(treat) - hit(ref)); every evidence page of every question must have both hits."""
    by = hit_table(items, hits, rep)
    out = []
    for qi, it in enumerate(items):
        vs = [by.get((qi, p), {}) for p in it["evidence_pages"]]
        assert all(treat in v and ref in v for v in vs), f"missing hits for question {qi}"
        out += [(qi, p, v[treat] - v[ref]) for p, v in zip(it["evidence_pages"], vs)]
    return out


def zmat(items, qis, xkey="X_e5", dataset_dummy=True):
    it = [items[i] for i in qis]
    cols = [np.ones(len(it)), np.log([r["n_ev"] for r in it]), [float(r["has_table"]) for r in it],
            np.log([r["doc_pages"] for r in it])]
    if dataset_dummy:
        cols.append([float(r["dataset"] == DS[1]) for r in it])
    elif all(r["dataset"] == DS[0] for r in it):   # MMLongBench-Doc alone: doc type, < 5 docs -> "other" (theory.md)
        ndoc = defaultdict(set)
        for r in it:
            ndoc[r["doc_type"]].add(r["doc_id"])
        typ = [r["doc_type"] if len(ndoc[r["doc_type"]]) >= 5 else "other" for r in it]
        for t in sorted(set(typ))[1:]:
            cols.append([float(x == t) for x in typ])
    return np.array([r[xkey] for r in it]), np.column_stack(cols).astype(float)


def predict_at(d, x, Z, w, g, x0):
    """Predicted d at X = x0 with covariates at their weighted means, and its CR1 SE (descriptive)."""
    G = int(g.max()) + 1
    D = np.column_stack([x, Z])
    bread = np.linalg.inv((D.T * w) @ D)
    theta = bread @ ((D.T * w) @ d)
    u = d - D @ theta
    S = np.stack([np.bincount(g, w * D[:, j] * u, G) for j in range(D.shape[1])], 1)
    V = G / (G - 1) * bread @ (S.T @ S) @ bread
    a = np.concatenate([[x0], (w @ Z) / w.sum()])
    return float(a @ theta), float(np.sqrt(a @ V @ a))


def slope_test(items, rows, span, keep=lambda it: True, xkey="X_e5", weighted=True, extra=None, x85=None):
    rows = [r for r in rows if keep(items[r[0]])]
    qi = np.array([r[0] for r in rows])
    d = np.array([r[2] for r in rows], float)
    dsets = {items[i]["dataset"] for i in qi}
    x, Z = zmat(items, qi, xkey, dataset_dummy=len(dsets) > 1)
    Z = Z[:, [0] + [j for j in range(1, Z.shape[1]) if np.ptp(Z[:, j]) > 0]]   # subsets: drop constant covariates
    if extra is not None:                         # interaction: test `extra` given x in Z
        Z = np.column_stack([Z, x]); x = extra(items, qi, x)
    w = 1 / np.array([items[i]["n_ev"] for i in qi], float) if weighted else np.ones(len(qi))
    g = compact(np.array([items[i]["doc_id"] for i in qi]))
    q = compact(qi)
    if weighted:
        d, x, Z, w, g = collapse_questions(d, x, Z, w, g, q)
    V = rademacher(g.max() + 1)
    p_sup, beta, _ = wcr(d, x, Z, w, g, 0.0, True, V)
    p_fal, _, _ = wcr(d, x, Z, w, g, SESOI / span, False, V)
    p_low, _, _ = wcr(d, x, Z, w, g, 0.0, False, V)
    theta, se = cr1_se(d, x, Z, w, g)
    pred85, se85 = predict_at(d, x, Z, w, g, x85) if x85 is not None else (np.nan, np.nan)
    return {"n_q": len(set(qi.tolist())), "docs": int(g.max() + 1), "beta": beta, "effect": beta * span,
            "se_eff": se[0] * span, "p_sup": p_sup, "p_fal": p_fal, "p_two": min(1.0, 2 * min(p_sup, p_low)),
            "pred85": pred85, "se85": se85}


def check_h3_rows(items, rows, by0, undefined=False):
    """Each H3 row must be a distinct P2-missed evidence page of its question, recoveries equal to the rep-0 hits;
    rows of the undefined list must carry undefined = True, measure rows must not."""
    seen = set()
    for r in rows:
        assert bool(r.get("undefined")) == undefined, "undefined flag does not match the file"
        it, v = items[r["qi"]], by0.get((r["qi"], r["page"]), {})
        assert (r["question_id"], r["doc_id"], r["n_ev"], r["dataset"]) == \
            (it["question_id"], it["doc_id"], it["n_ev"], it["dataset"]), "H3 row does not match conf_items"
        assert r["page"] in it["evidence_pages"] and v.get("P2") == 0, "H3 row is not a P2-missed evidence page"
        assert (r["rec_P3"], r["rec_P2m"]) == (v["P3"], v["P2m"]), "H3 recovery does not match the hits"
        assert (r["qi"], r["page"]) not in seen, "duplicate H3 row"
        seen.add((r["qi"], r["page"]))


def logistic_ms(items, rows_t, x15, x85, B_boot=999, seed=SEED):
    """v0.3 estimator (robustness): weighted logistic hit ~ Z + t + X + t*X on stacked (treat, ref) page rows;
    effect = [P(t=1) - P(t=0)] at X85 minus at X15, averaged over page rows with weights 1/n_ev (= per question);
    95% percentile interval from a document-cluster bootstrap."""
    qi = np.array([r[0] for r in rows_t])
    yt = np.array([r[1] for r in rows_t], float)
    yr = np.array([r[2] for r in rows_t], float)
    x, Z = zmat(items, qi)
    w = 1 / np.array([items[i]["n_ev"] for i in qi], float)
    docs = compact(np.array([items[i]["doc_id"] for i in qi]))
    design = lambda xv, tv, Zv: np.column_stack([Zv, tv, xv, tv * xv])

    def fit_effect(idx):
        n = len(idx)
        X_ = design(np.r_[x[idx], x[idx]], np.r_[np.ones(n), np.zeros(n)], np.r_[Z[idx], Z[idx]])
        y, ww = np.r_[yt[idx], yr[idx]], np.r_[w[idx], w[idx]]
        b = np.zeros(X_.shape[1])
        for _ in range(50):
            mu = 1 / (1 + np.exp(-np.clip(X_ @ b, -30, 30)))
            W = ww * np.maximum(mu * (1 - mu), 1e-9)
            step = np.linalg.solve((X_.T * W) @ X_ + 1e-8 * np.eye(len(b)), X_.T @ (ww * (y - mu)))
            b += step
            if np.abs(step).max() < 1e-8:
                break
        P = lambda xv, tv: 1 / (1 + np.exp(-np.clip(design(np.full(n, xv), np.full(n, tv), Z[idx]) @ b, -30, 30)))
        c = (P(x85, 1.0) - P(x85, 0.0)) - (P(x15, 1.0) - P(x15, 0.0))
        return float((w[idx] * c).sum() / w[idx].sum())

    est = fit_effect(np.arange(len(qi)))
    rng = np.random.default_rng(seed)
    members = [np.flatnonzero(docs == gid) for gid in range(docs.max() + 1)]
    boots = [fit_effect(np.concatenate([members[j] for j in rng.integers(0, len(members), len(members))]))
             for _ in range(B_boot)]
    return est, np.quantile(boots, [0.025, 0.975])


def h3a_logistic(items, rows, B_boot=999, seed=SEED):
    """H3(a) robustness (theory.md H3 row: low base rate -> logistic version): weighted logistic rec_P3 ~ dsim_sub +
    Z + sim_orig; effect = mean predicted recovery at the 85th minus the 15th percentile of dsim_sub (weights 1/n_ev);
    95% percentile interval from a document-cluster bootstrap."""
    f = lambda k: np.array([r[k] for r in rows], float)
    rec, sub, orig, ne = f("rec_P3"), f("dsim_sub"), f("sim_orig"), f("n_ev")
    _, Z = zmat(items, [r["qi"] for r in rows])
    Z = np.column_stack([Z, orig])
    w = 1 / ne
    s15, s85 = np.quantile(sub, [0.15, 0.85])
    docs = compact(np.array([r["doc_id"] for r in rows]))

    def eff(idx):
        X_ = np.column_stack([sub[idx], Z[idx]])
        b = np.zeros(X_.shape[1])
        for _ in range(50):
            mu = 1 / (1 + np.exp(-np.clip(X_ @ b, -30, 30)))
            W = w[idx] * np.maximum(mu * (1 - mu), 1e-9)
            step = np.linalg.solve((X_.T * W) @ X_ + 1e-8 * np.eye(len(b)), X_.T @ (w[idx] * (rec[idx] - mu)))
            b += step
            if np.abs(step).max() < 1e-8:
                break
        P = lambda s: 1 / (1 + np.exp(-np.clip(np.column_stack([np.full(len(idx), s), Z[idx]]) @ b, -30, 30)))
        return float((w[idx] * (P(s85) - P(s15))).sum() / w[idx].sum())

    rng = np.random.default_rng(seed)
    members = [np.flatnonzero(docs == g) for g in range(docs.max() + 1)]
    boots = [eff(np.concatenate([members[j] for j in rng.integers(0, len(members), len(members))])) for _ in range(B_boot)]
    return eff(np.arange(len(rows))), np.quantile(boots, [0.025, 0.975])


def h3_tests(items, rows, weight="n_ev", add_qdist=False):
    """Pre-registered: weight 1/n_ev, Z = [H1 covariates, sim_orig]. Sensitivity (theory.md H3 row): weight
    1/(number of P2-missed pages of the question); add the mean query-to-original distance as a covariate."""
    f = lambda k: np.array([r[k] for r in rows], float)
    rec, sub, para, orig, ne = f("rec_P3"), f("dsim_sub"), f("dsim_para"), f("sim_orig"), f("n_ev")
    qi = [r["qi"] for r in rows]
    _, Z = zmat(items, qi)
    Z = np.column_stack([Z, orig] + ([f("qdist")] if add_qdist else []))
    if weight == "n_ev":
        w = 1 / ne
    else:
        n_miss = defaultdict(int)
        for r in rows:
            n_miss[r["qi"]] += 1
        w = 1 / np.array([n_miss[r["qi"]] for r in rows], float)
    g = compact(np.array([r["doc_id"] for r in rows]))
    V = rademacher(g.max() + 1)
    span = np.subtract(*np.quantile(sub, [0.85, 0.15]))
    pa, beta, _ = wcr(rec, sub, Z, w, g, 0.0, True, V)
    pfa, _, _ = wcr(rec, sub, Z, w, g, SESOI / span, False, V)
    pb, mb, _ = wcr_mean(sub - para, w, g, 0.0, True, V)
    pfb, _, _ = wcr_mean(sub - para, w, g, 0.0, False, V)
    return {"n": len(rows), "docs": int(g.max() + 1), "span": span, "effect_a": beta * span, "p_sup_a": pa,
            "p_fal_a": pfa, "mean_b": mb, "p_sup_b": pb, "p_fal_b": pfb, "fallback": int(f("fallback").sum())}


REQ = ("dataset", "doc_id", "question_id", "evidence_pages", "n_ev", "has_table", "doc_pages", "X_e5", "X_gte")


def main(items_json, hits_json, rel_json, rel_undef_json, raw_json, xnotable_json, out_md, fusion):
    items = json.load(open(items_json, encoding="utf-8"))
    hits = json.load(open(hits_json, encoding="utf-8"))
    missing = {k for it in items for k in REQ if k not in it} | \
        {"doc_type" for it in items if it["dataset"] == DS[0] and "doc_type" not in it}
    assert not missing, f"conf_items lacks fields {missing}; rebuild it with pilot/conf_items.py"
    xn = json.load(open(xnotable_json, encoding="utf-8"))
    assert set(xn) == {it["question_id"] for it in items}, "table-free X does not cover conf_items"
    for it in items:
        it["X_notable"] = xn[it["question_id"]]
    by0 = hit_table(items, hits, 0)
    missed = {k for k, v in by0.items() if v.get("P2") == 0}   # every P2-missed evidence page at rep 0
    xq = np.array([it["X_e5"] for it in items])
    q15, q85 = np.quantile(xq, [0.15, 0.85])
    span = q85 - q15
    rows = {ref: page_rows(items, hits, ref) for ref in ("P2", "P2m")}
    res = {k: slope_test(items, rows[ref], span, x85=q85) for k, ref in (("H1", "P2"), ("H1b", "P2m"))}
    h3, h3_rows_all = {}, {}
    undef = json.load(open(rel_undef_json, encoding="utf-8"))
    check_h3_rows(items, undef, by0, undefined=True)
    for name, fn in (("rel", rel_json), ("raw", raw_json)):
        h3_rows = json.load(open(fn, encoding="utf-8"))
        h3_rows_all[name] = h3_rows
        check_h3_rows(items, h3_rows, by0)
        covered = {(r["qi"], r["page"]) for r in h3_rows}
        excluded = {(r["qi"], r["page"]) for r in undef} if name == "rel" else set()
        assert not covered & excluded and covered | excluded == missed, f"H3 {name} rows do not cover the P2-missed pages"
        h3[name] = h3_tests(items, h3_rows)
        h3[name]["undefined"] = len(excluded)
    p = {"H1": res["H1"]["p_sup"], "H1b": res["H1b"]["p_sup"], "H3": max(h3["rel"]["p_sup_a"], h3["rel"]["p_sup_b"])}
    thr = holm(p)
    out = {k: decide(res[k]["p_sup"], res[k]["p_fal"], thr[k]) for k in ("H1", "H1b")}
    out["H3"] = decide_h3(h3["rel"]["p_sup_a"], h3["rel"]["p_sup_b"], h3["rel"]["p_fal_a"], h3["rel"]["p_fal_b"], thr["H3"])
    fmt_thr = lambda t: "stopped" if t is None else f"{t:.4f}"
    L = [f"# Confirmatory analysis (theory.md v1); P2m / P3 fusion: {fusion}"
         f"{' (D11 fix; primary only if positive-control batch 3 passed)' if fusion == 'max' else ' (pre-registered RRF)'}\n",
         f"- {len(items)} questions / {len({i['doc_id'] for i in items})} docs / {sum(i['n_ev'] for i in items)} "
         f"evidence pages; rep 0; X_e5 question-level X15 / X85 = {q15:.3f} / {q85:.3f} (span {span:.3f}); "
         f"WCR-t CR1 Rademacher B = {B}, seed {SEED}; SESOI {SESOI}\n",
         "## Pre-registered decisions\n",
         "| test | effect (pp) | CR1 SE | p_sup | Holm threshold | p_fal | outcome |", "|---|---|---|---|---|---|---|"]
    for k in ("H1", "H1b"):
        r = res[k]
        L.append(f"| {k} (P3 - {'P2' if k == 'H1' else 'P2m'}) | {100 * r['effect']:+.1f} | {100 * r['se_eff']:.1f} | "
                 f"{r['p_sup']:.4f} | {fmt_thr(thr[k])} | {r['p_fal']:.4f} | **{out[k]}** |")
    h = h3["rel"]
    L.append(f"| H3 (relative; p = max(a, b)) | (a) {100 * h['effect_a']:+.1f}; (b) mean {h['mean_b']:+.3f} | | "
             f"{p['H3']:.4f} (a {h['p_sup_a']:.4f}, b {h['p_sup_b']:.4f}) | {fmt_thr(thr['H3'])} | "
             f"a {h['p_fal_a']:.4f}, b lower {h['p_fal_b']:.4f} (each vs .025) | **{out['H3']}** |")
    L += ["", "Predicted d at X85 (covariates at weighted means; descriptive, 95% CR1 interval): " + "; ".join(
        f"{k} {100 * res[k]['pred85']:+.1f} pp [{100 * (res[k]['pred85'] - 1.96 * res[k]['se85']):+.1f}, "
        f"{100 * (res[k]['pred85'] + 1.96 * res[k]['se85']):+.1f}]" for k in ("H1", "H1b")) + ".",
          "", "Nominal levels; simulated size of the support test ~0.056 at .05 and ~0.021 at Holm .0167 "
          "(size_check_covariates_cr1_*.md); H3(a) falsification simulated 0.037-0.043 at nominal .025.\n",
          "## H3 measures\n", "| measure | missed pages | undefined (excluded) | docs | fallback | (a) effect pp | p_sup a | p_fal a | (b) mean | p_sup b | lower p b |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for name in ("rel", "raw"):
        h = h3[name]
        L.append(f"| {name}{' (primary)' if name == 'rel' else ' (secondary)'} | {h['n']} | {h['undefined']} | {h['docs']} | {h['fallback']} | "
                 f"{100 * h['effect_a']:+.1f} | {h['p_sup_a']:.4f} | {h['p_fal_a']:.4f} | {h['mean_b']:+.4f} | "
                 f"{h['p_sup_b']:.4f} | {h['p_fal_b']:.4f} |")
    for label, kw in (("weight 1/missed pages", dict(weight="missed")), ("+ query-original distance covariate", dict(add_qdist=True))):
        h = h3_tests(items, h3_rows_all["rel"], **kw)
        L.append(f"| rel, sensitivity: {label} | {h['n']} | | {h['docs']} | {h['fallback']} | {100 * h['effect_a']:+.1f} | "
                 f"{h['p_sup_a']:.4f} | {h['p_fal_a']:.4f} | {h['mean_b']:+.4f} | {h['p_sup_b']:.4f} | {h['p_fal_b']:.4f} |")
    est, ci = h3a_logistic(items, h3_rows_all["rel"])
    L += ["", f"H3(a) logistic robustness (relative measure; recovery at dsim_sub 85th vs 15th pct, 95% doc-cluster "
          f"bootstrap B = 999): {100 * est:+.1f} pp [{100 * ci[0]:+.1f}, {100 * ci[1]:+.1f}].",
          "", "H3 measure note (theory.md, H3 measure section). Why: raw cosine has two opposite biases - short "
          "sub-questions have lower cosine to every page, and the max over k more diverse queries is higher for any "
          "page; retrieval depends only on within-document ranks, so z-scoring within the document removes the first "
          "and centring on the question's non-evidence pages removes the second. When: the document-relative measure "
          "was adopted after the raw-cosine practice pilot had shown (b) negative (lower-tail p = 0.021); it was "
          "computed on the practice docs only after being written into theory.md and code. Raw cosine is the "
          "pre-registered secondary measure. Simulated error rates of the falsification rules (nominal .025 each): "
          "(a) 0.037-0.043 at delta = SESOI; (b) 0.063 at a true mean of 0 (skewed paired difference); the combined H3 "
          "'falsified' error rate at the boundary can therefore reach about 0.1 (h3_power_rademacher_rel.md)."]
    # descriptive hit rates
    L += ["\n## Page hit rates (rep 0, 1/n_ev weighted)\n", "| dataset | P1 | P2 | P2m | P3 | B25 |", "|---|---|---|---|---|---|"]
    for ds in DS + ("all",):
        acc = defaultdict(lambda: [0.0, 0.0])
        for h_ in hits:
            if h_["rep"] == 0 and (ds == "all" or h_["dataset"] == ds):
                a = acc[h_["pipeline"]]; a[0] += h_["hit"] / h_["n_ev"]; a[1] += 1 / h_["n_ev"]
        L.append(f"| {ds} | " + " | ".join(f"{acc[pl][0] / acc[pl][1]:.3f}" for pl in ("P1", "P2", "P2m", "P3", "B25")) + " |")
    # heterogeneity and robustness (reported only)
    L += ["\n## Dataset heterogeneity and robustness (reported only; same pooled span)\n",
          "| check | ref | questions | docs | effect (pp) | CR1 SE | p_sup | p_fal | two-sided p |", "|---|---|---|---|---|---|---|---|---|"]
    inter = lambda items_, qi, x: x * np.array([float(items_[i]["dataset"] == DS[1]) for i in qi])
    checks = [(f"{ds} only", dict(keep=lambda it, ds=ds: it["dataset"] == ds)) for ds in DS]
    checks += [("dataset x X interaction (LongDocURL - MMLongBench-Doc slope)", dict(extra=inter)),
               ("unweighted", dict(weighted=False)), ("n_ev <= 5", dict(keep=lambda it: it["n_ev"] <= 5)),
               ("X = gte", dict(xkey="X_gte")), ("no table source", dict(keep=lambda it: not it["has_table"]))]
    checks.append(("X = table-free page text", dict(xkey="X_notable")))
    for ref in ("P2", "P2m"):
        for name, kw in checks:
            sp = span
            if kw.get("xkey") in ("X_gte", "X_notable"):
                sp = np.subtract(*np.quantile([it[kw["xkey"]] for it in items], [0.85, 0.15]))
            r = slope_test(items, rows[ref], sp, **kw)
            L.append(f"| {name} | {ref} | {r['n_q']} | {r['docs']} | {100 * r['effect']:+.1f} | {100 * r['se_eff']:.1f} | "
                     f"{r['p_sup']:.4f} | {r['p_fal']:.4f} | {r['p_two']:.4f} |")
        for rep in (1, 2):
            r = slope_test(items, page_rows(items, hits, ref, rep), span)
            L.append(f"| LLM rep {rep} | {ref} | {r['n_q']} | {r['docs']} | {100 * r['effect']:+.1f} | {100 * r['se_eff']:.1f} | "
                     f"{r['p_sup']:.4f} | {r['p_fal']:.4f} | {r['p_two']:.4f} |")
        r = slope_test(items, page_rows(items, hits, "P2" if ref == "P2" else "P2m_tok", treat="P3_tok"), span)
        L.append(f"| equal token budget (D4) | {ref} | {r['n_q']} | {r['docs']} | {100 * r['effect']:+.1f} | "
                 f"{100 * r['se_eff']:.1f} | {r['p_sup']:.4f} | {r['p_fal']:.4f} | {r['p_two']:.4f} |")
    L += ["\n## Logistic + marginal standardisation (v0.3 estimator; robustness, 95% doc-cluster bootstrap, B = 999)\n",
          "| ref | effect (pp) | 95% interval |", "|---|---|---|"]
    for ref in ("P2", "P2m"):
        rows_t = [(qi, by0[(qi, p)]["P3"], by0[(qi, p)][ref]) for qi, it in enumerate(items) for p in it["evidence_pages"]]
        est, ci = logistic_ms(items, rows_t, q15, q85)
        L.append(f"| {ref} | {100 * est:+.1f} | [{100 * ci[0]:+.1f}, {100 * ci[1]:+.1f}] |")

    open(out_md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:9])
