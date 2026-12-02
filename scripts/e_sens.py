"""Reviewer-requested sensitivity analyses (analysis/review-astra-carbon-2026-12-02.md; exploratory) from
pilot/sens_dump.py output. Doc-cluster bootstrap 95% percentile intervals (B = 1999, seed 20261202); hit = share of
a question's evidence pages in the top K (question-level mean = 1/n_ev page weighting, as the main analysis).
Sections: 0 checks against the main runs; 1 evidence gained / lost vs P2; 2 K x fusion grid (incl. P3s = sub-questions
without the original); 3 k strata; 4 M2 at reps 1-2 (temperature 0.7); 5 M1 sensitivity (e5 centring variants,
bandwidths, 1/n_ev weights, regression adjustment, BGE retriever-native diagnosis); 6 M4 with X_gte and M4b interval;
7 bootstrap p-values and Holm over the D15 family.
Usage: python e_sens.py CONF_ITEMS_JSON SENS_DUMP_JSON QWEN_HITS_MAX QWEN_HITS_RRF DS_HITS_MAX QWEN_H3_REL DS_H3_REL OUT_MD
"""
import json
import sys
from collections import defaultdict

import numpy as np

SEED, B = 20261202, 1999
ARMS = (("qwen", "Qwen"), ("ds", "DeepSeek"))


class Boot:
    """Doc-cluster bootstrap on per-unit arrays. Stats are computed from per-document sums, so every resample is a
    weighted sum (weights = how often each document was drawn)."""

    def __init__(self, docs):
        self.ud, self.inv = np.unique(np.asarray(docs), return_inverse=True)
        rng = np.random.default_rng(SEED)
        draws = rng.integers(0, len(self.ud), (B, len(self.ud)))
        self.W = np.stack([np.bincount(d, minlength=len(self.ud)) for d in draws]).astype(float)   # (B, ndocs)

    def sums(self, v):
        return np.bincount(self.inv, weights=np.asarray(v, dtype=float), minlength=len(self.ud))

    def ratio(self, num, den):
        """sum(num) / sum(den): point, lo, hi, bootstrap two-sided p (share of resamples on the other side of 0)."""
        n, d = self.sums(num), self.sums(den)
        pt = n.sum() / d.sum()
        bs = (self.W @ n) / (self.W @ d)
        return summ(pt, bs)

    def mean(self, v, w=None):
        v = np.asarray(v, dtype=float)
        w = np.ones_like(v) if w is None else np.asarray(w, dtype=float)
        return self.ratio(v * w, w)

    def corr(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        S = [self.sums(a) for a in (np.ones_like(x), x, y, x * x, y * y, x * y)]
        def r(t):   # centred (co)variances from sums; zero or negative variance -> undefined (NaN)
            n, sx, sy, sxx, syy, sxy = (np.asarray(v, float) for v in t)
            vx, vy = sxx / n - (sx / n) ** 2, syy / n - (sy / n) ** 2
            ok = (vx > 1e-12 * np.maximum(sxx / n, 1e-300)) & (vy > 1e-12 * np.maximum(syy / n, 1e-300))
            with np.errstate(invalid="ignore", divide="ignore"):
                return np.where(ok, (sxy / n - sx * sy / n ** 2) / np.sqrt(np.where(ok, vx * vy, 1.0)), np.nan)
        return summ(r([s.sum() for s in S]), r([self.W @ s for s in S]))

    def intercept(self, x, y, w=None):
        """Weighted least-squares intercept of y on x (y at x = 0)."""
        x, y = np.asarray(x, float), np.asarray(y, float)
        w = np.ones_like(x) if w is None else np.asarray(w, float)
        S = [self.sums(a) for a in (w, w * x, w * y, w * x * x, w * x * y)]
        def a(t):   # singular design (no spread in x) -> undefined (NaN)
            n, sx, sy, sxx, sxy = (np.asarray(v, float) for v in t)
            vx = sxx / n - (sx / n) ** 2
            ok = vx > 1e-12 * np.maximum(sxx / n, 1e-300)
            with np.errstate(invalid="ignore", divide="ignore"):
                b = np.where(ok, (sxy / n - sx * sy / n ** 2) / np.where(ok, vx, 1.0), np.nan)
                return (sy - b * sx) / n
        return summ(a([s.sum() for s in S]), a([self.W @ s for s in S]))


def summ(pt, bs):
    """Point, 95% percentile interval, two-sided bootstrap p. Undefined (NaN) when the point estimate is undefined or
    more than 5% of resamples are (e.g. an empty stratum or a singular regression); otherwise invalid draws are dropped."""
    bs = np.asarray(bs, float)
    ok = np.isfinite(bs)
    if not np.isfinite(pt) or ok.mean() < 0.95:
        return (float("nan"),) * 4
    bs = bs[ok]
    lo, hi = np.quantile(bs, [0.025, 0.975])
    p = min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean()))
    return float(pt), float(lo), float(hi), float(max(p, 1 / B))


def fmt(t, scale=100, d=1, unit=""):
    pt, lo, hi, _ = t
    if not np.isfinite(pt):
        return "n/a"
    f = f"{{:+.{d}f}}"
    return f"{f.format(scale * pt)} [{f.format(scale * lo)}, {f.format(scale * hi)}]{unit}"


def holm(ps):
    """Holm over the defined p-values only; undefined tests stay NaN and are not counted in the family."""
    ps = np.asarray(ps, float)
    adj = np.full(len(ps), np.nan)
    idx = [i for i in np.argsort(ps) if np.isfinite(ps[i])]
    run = 0.0
    for r, j in enumerate(idx):
        run = max(run, (len(idx) - r) * ps[j])
        adj[j] = min(1.0, run)
    return adj


def main(items_json, dump_json, qh_max, qh_rrf, dh_max, q_rel, d_rel, out_md):
    items = json.load(open(items_json, encoding="utf-8"))
    qid = {it["question_id"]: it for it in items}
    dump = json.load(open(dump_json, encoding="utf-8"))
    L = {}
    for r in dump["lists"]:
        L[(r["arm"], r["question_id"], r["rep"], r["fusion"], r["pipeline"])] = r
    qs = [it["question_id"] for it in items if ("base", it["question_id"], 0, "max", "P2") in L]
    if len(qs) < len(items):
        print(f"WARNING: dump covers {len(qs)} / {len(items)} questions (smoke test?)")
    docs = [qid[q]["doc_id"] for q in qs]
    bt = Boot(docs)
    ev = {q: set(qid[q]["evidence_pages"]) for q in qs}
    out = ["# Reviewer sensitivity analyses (exploratory) — 2026-12-02", "",
           f"Source: `{dump_json}`; {len(qs)} questions / {len(set(docs))} docs. Doc-cluster bootstrap B = {B}, seed {SEED}; "
           "hit = share of evidence pages in the top K (1/n_ev weighting). Fallback questions (Qwen) keep P2m = P3 = P2, as in the main analysis.", ""]

    def pages(arm, q, pl, K, fusion="max", rep=0):
        a = "base" if pl == "P2" else arm
        return L[(a, q, 0 if pl == "P2" else rep, "max" if pl == "P2" else fusion, pl)]["pages"][:K]

    def hit(arm, pl, K=5, fusion="max", rep=0, sel=None):
        return np.array([len(set(pages(arm, q, pl, K, fusion, rep)) & ev[q]) / len(ev[q]) for q in (sel or qs)])

    kk = {arm: {q: L[(arm, q, 0, "max", "P3")]["k"] for q in qs} for arm, _ in ARMS}
    fb = {arm: {q: L[(arm, q, 0, "max", "P3")]["fallback"] for q in qs} for arm, _ in ARMS}

    # 0. checks against the main runs
    out += ["## 0. Checks against the main runs", ""]
    for arm, hp, fu in (("qwen", qh_max, "max"), ("ds", dh_max, "max"), ("qwen", qh_rrf, "rrf")):
        H = json.load(open(hp, encoding="utf-8"))
        H = H["hits"] if isinstance(H, dict) else H
        bad = n = 0
        for h in H:
            if h["pipeline"] not in ("P2", "P2m", "P3") or (fu == "rrf" and h["rep"] != 0) or h["question_id"] not in ev:
                continue
            q = h["question_id"]
            got = int(h["page"] in pages(arm, q, h["pipeline"], 5, fu, h["rep"]))
            n += 1; bad += got != h["hit"]
        out.append(f"- {arm} {fu}: {bad} / {n} hit rows differ from the main run")
    for arm, rp in (("qwen", q_rel), ("ds", d_rel)):
        R = {(r["question_id"], r["page"]): r for r in json.load(open(rp, encoding="utf-8"))
             if not r["fallback"] and r["question_id"] in ev}
        P = {(r["question_id"], r["page"]): r for r in dump["pages"] if r["arm"] == arm and not r["e5"].get("undefined")
             and r["page"] not in pages(arm, r["question_id"], "P2", 5)}
        common = [k for k in R if k in P]
        fields = (("dsim_sub", "dsim_sub"), ("dsim_para", "dsim_para"), ("c_0", "sim_orig"))
        dev = {fd: max((abs(P[k]["e5"][fd] - R[k][fr]) for k in common), default=float("nan")) for fd, fr in fields}
        miss_k, extra_k = sorted(set(R) - set(P)), sorted(set(P) - set(R))
        out.append(f"- {arm} e5 frozen measure: expected {len(R)} missed pages, dump {len(P)}, matched {len(common)} "
                   f"(missing {len(miss_k)}, extra {len(extra_k)}); max |error| "
                   + ", ".join(f"{fd} (vs {fr}) {dev[fd]:.2e}" for fd, fr in fields))
        for lab, ks in (("missing", miss_k), ("extra", extra_k)):
            if ks:
                out.append(f"  - {lab} (question_id, page): " + "; ".join(f"{q} p{pg}" for q, pg in ks[:50])
                           + (" …" if len(ks) > 50 else ""))
    for arm, an in ARMS:
        fbq = [q for q in qs if fb[arm][q]]
        bad = sum(pages(arm, q, pl, 5) != pages(arm, q, "P2", 5) for q in fbq for pl in ("P2m", "P3", "P3s"))
        out.append(f"- {arm}: fallback questions {len(fbq)}; P2m / P3 / P3s top-5 lists differing from P2: {bad}")
        mis = tot = 0
        for r in dump["pages"]:
            if r["arm"] != arm:
                continue
            for s_ in ("P2", "P2m", "P3", "P3s"):
                rk = r["bge"][s_]["rank"]
                tot += 1; mis += (rk is not None and rk <= 5) != (r["page"] in pages(arm, r["question_id"], s_, 5))
        out.append(f"- {arm}: BGE diagnostic rank <= 5 vs retrieved top-5 membership: {mis} / {tot} disagree")
    out.append("")

    # 1. evidence gained / lost vs P2 (max, K = 5, rep 0)
    out += ["## 1. Evidence pages gained / lost relative to P2 (max fusion, K = 5; pp of evidence, 1/n_ev)", "",
            "| arm | pipeline | stratum | questions | gained | lost | net (= hit diff) | pages swapped / question |",
            "|---|---|---|---|---|---|---|---|"]
    strata = {"all": lambda arm, q: True, "k = 1": lambda arm, q: kk[arm][q] == 1 and not fb[arm][q],
              "k >= 2": lambda arm, q: kk[arm][q] >= 2 and not fb[arm][q],
              "MMLongBench-Doc": lambda arm, q: qid[q]["dataset"] == "MMLongBench-Doc",
              "LongDocURL": lambda arm, q: qid[q]["dataset"] == "LongDocURL"}
    for arm, an in ARMS:
        for pl in ("P2m", "P3"):
            for sn, f in strata.items():
                sel = [q for q in qs if f(arm, q)]
                b = Boot([qid[q]["doc_id"] for q in sel])
                p2 = {q: set(pages(arm, q, "P2", 5)) for q in sel}
                pp = {q: set(pages(arm, q, pl, 5)) for q in sel}
                g = [len((pp[q] - p2[q]) & ev[q]) / len(ev[q]) for q in sel]
                l = [len((p2[q] - pp[q]) & ev[q]) / len(ev[q]) for q in sel]
                sw = np.mean([len(pp[q] - p2[q]) for q in sel])
                out.append(f"| {an} | {pl} | {sn} | {len(sel)} | {fmt(b.mean(g))} | {fmt(b.mean(l))} | "
                           f"{fmt(b.mean(np.array(g) - np.array(l)))} | {sw:.2f} |")
    out.append("")

    # 2. K x fusion grid
    out += ["## 2. K x fusion (rep 0): hit rates and paired differences (pp)", "",
            "| arm | fusion | K | P2 | P2m | P3 | P3s | P3 − P2 | P3 − P2m | P3s − P2 | M2 shared(P2m) − shared(P3) |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for arm, an in ARMS:
        for fu in ("max", "rrf"):
            for K in (3, 5, 10):
                h = {pl: hit(arm, pl, K, fu) for pl in ("P2", "P2m", "P3", "P3s")}
                keep = [i for i, q in enumerate(qs) if not fb[arm][q]]
                sh = lambda pl: np.array([len(set(pages(arm, qs[i], pl, K, fu)) & set(pages(arm, qs[i], "P2", K)))
                                          for i in keep])
                bk = Boot([docs[i] for i in keep])
                out.append(f"| {an} | {fu} | {K} | " + " | ".join(f"{100 * h[p].mean():.1f}" for p in ("P2", "P2m", "P3", "P3s"))
                           + f" | {fmt(bt.mean(h['P3'] - h['P2']))} | {fmt(bt.mean(h['P3'] - h['P2m']))} | "
                           f"{fmt(bt.mean(h['P3s'] - h['P2']))} | {fmt(bk.mean(sh('P2m') - sh('P3')), 1, 2)} |")
    out.append("")

    # 3. k strata (max, K = 5)
    out += ["## 3. By number of sub-questions k (max, K = 5; k chosen by the generator, descriptive)", "",
            "| arm | stratum | questions | P3 − P2 | P3 − P2m |", "|---|---|---|---|---|"]
    for arm, an in ARMS:
        for sn in ("k = 1", "k >= 2"):
            sel = [q for q in qs if strata[sn](arm, q)]
            b = Boot([qid[q]["doc_id"] for q in sel])
            h = {pl: hit(arm, pl, sel=sel) for pl in ("P2", "P2m", "P3")}
            out.append(f"| {an} | {sn} | {len(sel)} | {fmt(b.mean(h['P3'] - h['P2']))} | {fmt(b.mean(h['P3'] - h['P2m']))} |")
    out.append("")

    # 4. M2 at reps 1-2 (temperature 0.7)
    out += ["## 4. M2 (pages shared with P2: P2m − P3) by generation rep (max, K = 5)", "",
            "| arm | rep 0 (T = 0) | rep 1 (T = 0.7) | rep 2 (T = 0.7) |", "|---|---|---|---|"]
    for arm, an in ARMS:
        cells = []
        for rep in (0, 1, 2):
            keep = [q for q in qs if not L[(arm, q, rep, "max", "P3")]["fallback"]]
            sh = lambda pl: np.array([len(set(pages(arm, q, pl, 5, "max", rep)) & set(pages(arm, q, "P2", 5))) for q in keep])
            cells.append(fmt(Boot([qid[q]["doc_id"] for q in keep]).mean(sh("P2m") - sh("P3")), 1, 2) + f" (n {len(keep)})")
        out.append(f"| {an} | " + " | ".join(cells) + " |")
    out.append("")

    # 5. M1 sensitivity
    out += ["## 5. M1 sensitivity: recovery P3 − P2m on P2-missed evidence pages at equal closeness", "",
            "Frozen M1 (D15): |dsim_sub − dsim_para| <= 0.2 on the mean-centred e5 measure, unweighted pages. "
            "Variants: bandwidth; SD-standardised centring (sz); mid-rank percentile among the question's non-evidence pages "
            "(pct); max including the original question (suffix 0); 1/n_ev weights; regression intercept (difference at "
            "zero closeness gap, all missed pages); BGE best-chunk percentile (retriever-native).", "",
            "| arm | variant | pages | P3 rec % | P2m rec % | P3 − P2m (pp) |", "|---|---|---|---|---|---|"]
    m1p, m1rows, missed = {}, {}, {}
    for arm, an in ARMS:
        missed[arm] = []   # all non-fallback P2-missed evidence pages (dump has page rows only for non-fallback questions)
        for r in dump["pages"]:
            if r["arm"] != arm or r["page"] in pages(arm, r["question_id"], "P2", 5):
                continue
            q = r["question_id"]
            missed[arm].append(dict(r, rec3=int(r["page"] in pages(arm, q, "P3", 5)),
                                    rec2m=int(r["page"] in pages(arm, q, "P2m", 5))))
        rows = m1rows[arm] = [r for r in missed[arm] if not r["e5"].get("undefined")]   # e5 measure defined
        e = lambda r, f: r["e5"][f]
        variants = [("frozen (c, τ 0.2)", lambda r: abs(e(r, "dsim_sub") - e(r, "dsim_para")) <= 0.2, None)]
        variants += [(f"c, τ {t}", (lambda t: lambda r: abs(e(r, "dsim_sub") - e(r, "dsim_para")) <= t)(t), None)
                     for t in (0.05, 0.1, 0.3, 0.5)]
        variants += [("frozen, weight 1/n_ev", variants[0][1], lambda r: 1 / r["n_ev"])]
        variants += [(f"sz (÷ SD), τ {t}", (lambda t: lambda r: e(r, "sz_sub") is not None and e(r, "sz_para") is not None
                                             and abs(e(r, "sz_sub") - e(r, "sz_para")) <= t)(t), None) for t in (0.1, 0.2)]
        variants += [(f"pct, τ {t}", (lambda t: lambda r: abs(e(r, "pct_sub") - e(r, "pct_para")) <= t)(t), None)
                     for t in (0.01, 0.02, 0.05)]
        variants += [(f"pct incl. q0, τ {t}", (lambda t: lambda r: abs(e(r, "pct_sub0") - e(r, "pct_para0")) <= t)(t), None)
                     for t in (0.02, 0.05)]
        variants += [(f"BGE pct, τ {t}", (lambda t: lambda r: r["bge"]["P3"]["pct"] is not None and r["bge"]["P2m"]["pct"]
                                          is not None and abs(r["bge"]["P3"]["pct"] - r["bge"]["P2m"]["pct"]) <= t)(t), None)
                     for t in (0.01, 0.02)]
        for vn, f, w in variants:
            pool = missed[arm] if vn.startswith("BGE") else rows   # BGE variants do not need the e5 measure
            sel = [r for r in pool if f(r)]
            if not sel:
                out.append(f"| {an} | {vn} | 0 | | | — |")
                continue
            b = Boot([r["doc_id"] for r in sel])
            ww = None if w is None else [w(r) for r in sel]
            res = b.mean([r["rec3"] - r["rec2m"] for r in sel], ww)
            if vn.startswith("frozen (c"):
                m1p[arm] = res[3]
            out.append(f"| {an} | {vn} | {len(sel)} | {100 * np.average([r['rec3'] for r in sel], weights=ww):.1f} | "
                       f"{100 * np.average([r['rec2m'] for r in sel], weights=ww):.1f} | {fmt(res)} |")
        b = Boot([r["doc_id"] for r in rows])
        y = [r["rec3"] - r["rec2m"] for r in rows]
        for vn, x in (("regression on c gap", [e(r, "dsim_sub") - e(r, "dsim_para") for r in rows]),
                      ("regression on pct gap", [e(r, "pct_sub") - e(r, "pct_para") for r in rows])):
            out.append(f"| {an} | {vn} (intercept) | {len(rows)} | | | {fmt(b.intercept(x, y))} |")
    out += ["", "Paired closeness gap on the frozen M1 pages (does equal mean-centred closeness hide a rank advantage?):", ""]
    for arm, an in ARMS:
        sel = [r for r in m1rows[arm] if abs(r["e5"]["dsim_sub"] - r["e5"]["dsim_para"]) <= 0.2]
        cells = []
        for lab, g, sc, d in (("pct_sub − pct_para", lambda r: (r["e5"]["pct_sub"], r["e5"]["pct_para"]), 100, " pct-points"),
                              ("sz_sub − sz_para", lambda r: (r["e5"]["sz_sub"], r["e5"]["sz_para"]), 1, ""),
                              ("BGE pct P3 − P2m", lambda r: (r["bge"]["P3"]["pct"], r["bge"]["P2m"]["pct"]), 100, " pct-points")):
            ok = [r for r in sel if None not in g(r)]   # both values defined
            res = Boot([r["doc_id"] for r in ok]).mean([g(r)[0] - g(r)[1] for r in ok]) if ok else (float("nan"),) * 4
            cells.append(f"{lab} = {fmt(res, sc, 2 if sc == 100 else 3, d)} (n {len(ok)})")
        out.append(f"- {an} ({len(sel)} frozen-M1 pages): " + "; ".join(cells))
    out += ["", "BGE diagnosis on all non-fallback P2-missed pages (independent of the e5 measure; max fusion): target-page "
            "score vs 5th-page cutoff. Pages no chunk covers have no score; documents with < 5 ranked pages have no cutoff.", "",
            "| arm | set | missed pages | with score | with cutoff | mean target score | mean 5th-page cutoff | recovered % (all) |",
            "|---|---|---|---|---|---|---|---|"]
    for arm, an in ARMS:
        rows = missed[arm]
        for s in ("P2", "P2m", "P3", "P3s"):
            sc = [r["bge"][s]["score"] for r in rows if r["bge"][s]["score"] is not None]
            cu = [r["bge"][s]["cut5"] for r in rows if r["bge"][s]["cut5"] is not None]
            rec = [r["bge"][s]["rank"] is not None and r["bge"][s]["rank"] <= 5 for r in rows]
            out.append(f"| {an} | {s} | {len(rows)} | {len(sc)} | {len(cu)} | {np.mean(sc):.4f} | {np.mean(cu):.4f} | "
                       f"{100 * np.mean(rec):.1f} |")
        only3 = [r for r in rows if r["rec3"] and not r["rec2m"]]
        only2 = [r for r in rows if r["rec2m"] and not r["rec3"]]
        def lift(rr, a, o):
            ok = [r for r in rr if r["bge"][a]["score"] is not None and r["bge"][o]["cut5"] is not None]
            return np.mean([r["bge"][a]["score"] > r["bge"][o]["cut5"] for r in ok]) if ok else float("nan")
        out.append(f"| {an} | discordant | P3 only {len(only3)} / P2m only {len(only2)} | "
                   f"P3-only pages whose P3 score beats P2m's cutoff: {100 * lift(only3, 'P3', 'P2m'):.0f}% | "
                   f"P2m-only pages whose P2m score beats P3's cutoff: {100 * lift(only2, 'P2m', 'P3'):.0f}% | |")
    out.append("")

    # 6. M4 with X_gte; M4b interval
    out += ["## 6. M4 (all non-fallback, defined P2-missed pages)", ""]
    m4p = {}
    for arm, an in ARMS:
        rows = m1rows[arm]
        b = Boot([r["doc_id"] for r in rows])
        x5 = [qid[r["question_id"]]["X_e5"] for r in rows]
        xg = [qid[r["question_id"]]["X_gte"] for r in rows]
        y = [r["e5"]["dsim_sub"] for r in rows]
        r5 = b.corr(x5, y); m4p[arm] = r5[3]
        t1, t2 = np.quantile([it["X_e5"] for it in items], [1 / 3, 2 / 3])
        lo = [r for r in rows if qid[r["question_id"]]["X_e5"] <= t1]
        hi = [r for r in rows if qid[r["question_id"]]["X_e5"] > t2]
        n_hi, n_lo = len(hi), len(lo)
        bb = Boot([r["doc_id"] for r in hi + lo])
        ih = np.array([1.0] * n_hi + [0.0] * n_lo); il = 1 - ih
        rv = np.array([r["rec3"] for r in hi + lo], float)
        S = [bb.sums(a) for a in (rv * ih, ih, rv * il, il)]
        f = lambda t: t[0] / t[1] - t[2] / t[3]
        hl = summ(f([s.sum() for s in S]), f([bb.W @ s for s in S]))
        out.append(f"- {an}: M4a r(X_e5, dsim_sub) = {fmt(r5, 1, 3)}; r(X_gte, dsim_sub) = {fmt(b.corr(xg, y), 1, 3)}; "
                   f"M4b P3 recovery high − low X tercile = {fmt(hl)} pp ({n_hi} / {n_lo} pages)")
    out.append("")

    # 7. Holm over the D15 family per arm (bootstrap two-sided p)
    out += ["## 7. D15 family: bootstrap two-sided p and Holm adjustment (M1 frozen, M2, M3, M4a)", ""]
    for arm, an in ARMS:
        keep = [q for q in qs if not fb[arm][q]]
        bk = Boot([qid[q]["doc_id"] for q in keep])
        sh = lambda pl: np.array([len(set(pages(arm, q, pl, 5)) & set(pages(arm, q, "P2", 5))) for q in keep])
        m2 = bk.mean(sh("P2m") - sh("P3"))
        new = lambda pl: [set(pages(arm, q, pl, 5)) - set(pages(arm, q, "P2", 5)) for q in keep]
        n3, n2 = new("P3"), new("P2m")
        e3 = np.array([len(n & ev[q]) for n, q in zip(n3, keep)], float); c3 = np.array([len(n) for n in n3], float)
        e2 = np.array([len(n & ev[q]) for n, q in zip(n2, keep)], float); c2 = np.array([len(n) for n in n2], float)
        S = [bk.sums(a) for a in (e3, c3, e2, c2)]
        f = lambda t: t[0] / np.maximum(t[1], 1) - t[2] / np.maximum(t[3], 1)   # e_mech.py: max(total new pages, 1)
        m3 = summ(f([s.sum() for s in S]), f([bk.W @ s for s in S]))
        ps = np.array([m1p.get(arm, float("nan")), m2[3], m3[3], m4p[arm]])
        adj = holm(ps)
        out.append(f"- {an}: M1 p {ps[0]:.4f} (Holm {adj[0]:.4f}); M2 {fmt(m2, 1, 2)} p {ps[1]:.4f} (Holm {adj[1]:.4f}); "
                   f"M3 {fmt(m3, 1, 3)} p {ps[2]:.4f} (Holm {adj[2]:.4f}); M4a p {ps[3]:.4f} (Holm {adj[3]:.4f})")
    # 8. dispersion slope by k stratum (descriptive; weighted linear fit without covariates, page-level d, 1/n_ev)
    x15, x85 = np.quantile([it["X_e5"] for it in items], [0.15, 0.85])
    out += ["", "## 8. Dispersion slope by k stratum (max, K = 5; weighted linear fit of page-level hit difference on X, "
            f"no covariates; effect = slope x (X85 − X15) = slope x {x85 - x15:.3f}; pp)", "",
            "| arm | stratum | questions | P3 − P2 | P3 − P2m |", "|---|---|---|---|---|"]
    for arm, an in ARMS:
        for sn in ("all", "k = 1", "k >= 2"):
            sel = [q for q in qs if strata[sn](arm, q)]
            cells = []
            for ref in ("P2", "P2m"):
                X, D, W, Dc = [], [], [], []
                for q in sel:
                    p3, pr = set(pages(arm, q, "P3", 5)), set(pages(arm, q, ref, 5))
                    for pg in ev[q]:
                        X.append(qid[q]["X_e5"]); D.append(int(pg in p3) - int(pg in pr)); W.append(1 / len(ev[q]))
                        Dc.append(qid[q]["doc_id"])
                if not X:
                    cells.append("n/a")
                    continue
                bb = Boot(Dc)
                X, D, W = np.array(X), np.array(D, float), np.array(W)
                S = [bb.sums(v) for v in (W, W * X, W * D, W * X * X, W * X * D)]
                def sl(t):
                    n, sx, sy, sxx, sxy = t
                    return (n * sxy - sx * sy) / (n * sxx - sx ** 2) * (x85 - x15)
                cells.append(fmt(summ(sl([v.sum() for v in S]), sl([bb.W @ v for v in S]))))
            out.append(f"| {an} | {sn} | {len(sel)} | {cells[0]} | {cells[1]} |")
    open(out_md, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(*sys.argv[1:9])
