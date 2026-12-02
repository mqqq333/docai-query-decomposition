"""Stage D exploratory analyses E1-E5 + answer-extraction consistency (theory.md table rows E1-E5, plan.md stage D).
Descriptive only (no falsification; the positive control failed, D12). Max fusion (D11) for P2m / P3 / P3-GPT.
Inputs: conf_items, conf_max hits (rep 0), scored answers (d_score.py, Qwen extraction), scored answers with the GPT
extraction on the 200-row sample, E5 hits (e5_retrieval.py), d_pages.json (reader pages; checked against the hits).
Usage: python e_analysis.py CONF_ITEMS CONF_MAX_HITS D_SCORED D_SCORED_GPT E5_HITS D_PAGES OUT_MD
(pass "-" for D_SCORED, D_SCORED_GPT, E5_HITS or D_PAGES if not available yet)."""
import json
import sys
from collections import defaultdict

import numpy as np

from conf_analysis import DS, SEED, hit_table, page_rows, slope_test

PIPES = ("P1", "P2", "P2m", "P3", "B25")
SUBSETS = (("pooled", lambda it: True), (DS[0], lambda it: it["dataset"] == DS[0]),
           (DS[1], lambda it: it["dataset"] == DS[1]))


def boot_ci(vals, docs, B=1999, seed=SEED):
    """Mean and 95% document-cluster bootstrap percentile interval."""
    vals, docs = np.asarray(vals, float), np.asarray(docs)
    ud = sorted(set(docs.tolist()))
    idx = [np.flatnonzero(docs == d) for d in ud]
    rng = np.random.default_rng(seed)
    bs = [vals[np.concatenate([idx[j] for j in rng.integers(0, len(ud), len(ud))])].mean() for _ in range(B)]
    lo, hi = np.quantile(bs, [0.025, 0.975])
    return float(vals.mean()), float(lo), float(hi)


def fmt_pp(m, lo, hi):
    return f"{100 * m:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}]"


def fmt_rate(m, lo, hi):
    return f"{m:.3f} [{lo:.3f}, {hi:.3f}]"


def wmean_hits(items, by0, pl, ds):
    """Evidence-page hit rate with weights 1/n_ev (= mean of question-level recall)."""
    v = [np.mean([by0[(qi, p)][pl] for p in it["evidence_pages"]]) for qi, it in enumerate(items) if it["dataset"] == ds]
    return float(np.mean(v))


def main(items_json, hits_json, scored_json, scored_gpt_json, e5_json, pages_json, out_md):
    items = json.load(open(items_json, encoding="utf-8"))
    hits = json.load(open(hits_json, encoding="utf-8"))
    by0 = hit_table(items, hits, 0)
    xq = np.array([it["X_e5"] for it in items])
    q15, q85 = np.quantile(xq, [0.15, 0.85])
    span = q85 - q15
    qid = {it["question_id"]: qi for qi, it in enumerate(items)}
    L = ["# Exploratory analyses E1-E5 (theory.md; descriptive: the positive control failed, D12; "
         "P2m / P3 max fusion, D11)", ""]

    if pages_json != "-":   # reader pages must reproduce the retrieval hits of runs/conf_max
        D = json.load(open(pages_json, encoding="utf-8"))
        rows_c = [r for r in D["rows"] if r["question_id"] in qid]
        bad = sum([bool(by0[(qid[r["question_id"]], p)][r["pipeline"]]) for p in items[qid[r["question_id"]]]["evidence_pages"]]
                  != r["hits"] for r in rows_c)
        L += [f"Reader-page check: {bad} of {len(rows_c)} (question, pipeline) page lists disagree with the conf_max hits.", ""]

    L += ["## E3 (P2 vs P1) and E4 (B25 vs P2): evidence-page hit, rep 0", "",
          "| dataset | " + " | ".join(PIPES) + " |", "|---|" + "---|" * len(PIPES)]
    for ds in DS:
        L.append(f"| {ds} | " + " | ".join(f"{wmean_hits(items, by0, pl, ds):.3f}" for pl in PIPES) + " |")
    L += ["", "Slope of d on X (weighted LPM and WCR-t as in H1; effect = beta x (X85 - X15) in pp; descriptive):", "",
          "| comparison | subset | n_q | effect (pp) | two-sided p |", "|---|---|---|---|---|"]
    for name, ref, treat in (("E3: P2 - P1", "P1", "P2"), ("E4: B25 - P2", "P2", "B25")):
        rows = page_rows(items, hits, ref, treat=treat)
        for sub, keep in SUBSETS:
            s = slope_test(items, rows, span, keep=keep)
            L.append(f"| {name} | {sub} | {s['n_q']} | {100 * s['effect']:+.1f} | {s['p_two']:.4f} |")
    for ds in DS:
        b = [(by0[(qi, p)]["B25"], by0[(qi, p)]["P2"]) for qi, it in enumerate(items) if it["dataset"] == ds
             for p in it["evidence_pages"]]
        L.append(f"\nE4 {ds}: evidence pages hit only by BM25 {np.mean([x == 1 and y == 0 for x, y in b]):.3f}, "
                 f"only by bge-m3 (P2) {np.mean([x == 0 and y == 1 for x, y in b]):.3f}, "
                 f"by both {np.mean([x == 1 and y == 1 for x, y in b]):.3f}.")

    if e5_json != "-":
        e5 = json.load(open(e5_json, encoding="utf-8"))
        rows = page_rows(items, hits + e5, "P3", treat="P3gpt")
        L += ["", "## E5: P3-GPT (auto/gpt-6.2-sol sub-questions) vs P3 (Qwen3.5-9B), rep 0, max fusion", ""]
        byq = defaultdict(list)
        for qi, p, d in rows:
            byq[qi].append(d)
        m, lo, hi = boot_ci([np.mean(v) for v in byq.values()], [items[qi]["doc_id"] for qi in byq])
        L.append(f"- mean d = hit(P3-GPT) - hit(P3), question level: {fmt_pp(m, lo, hi)} pp (doc bootstrap 95%)")
        for sub, keep in SUBSETS:
            s = slope_test(items, rows, span, keep=keep)
            L.append(f"- slope on X, {sub}: effect {100 * s['effect']:+.1f} pp, two-sided p {s['p_two']:.4f} (n_q {s['n_q']})")
        g1 = {h["qi"]: h for h in e5}
        ks = [h["k"] for h in g1.values()]
        L.append(f"- GPT k distribution {dict(sorted((k, ks.count(k)) for k in set(ks)))}; fallbacks "
                 f"{sum(h['fallback'] for h in g1.values())}; mean words of all sub-questions "
                 f"{np.mean([h['sub_words'] for h in g1.values()]):.1f}")

    if scored_json != "-":
        S = json.load(open(scored_json, encoding="utf-8"))
        L += ["", "## E2: answer accuracy (official scorers, auto/deepseek-v4.1-flash reader + extraction, D13) vs page hit", "",
              "| dataset | pipeline | page hit | Acc | n |", "|---|---|---|---|---|"]
        acc = {}
        for ds in DS:
            for pl in PIPES:
                rs = [r for r in S if r["dataset"] == ds and r["pipeline"] == pl and r["question_id"] in qid]
                acc[(ds, pl)] = float(np.mean([r["score"] for r in rs]))
                L.append(f"| {ds} | {pl} | {wmean_hits(items, by0, pl, ds):.3f} | {acc[(ds, pl)]:.3f} | {len(rs)} |")
        for ds in DS:
            rh = sorted(PIPES, key=lambda pl: -wmean_hits(items, by0, pl, ds))
            ra = sorted(PIPES, key=lambda pl: -acc[(ds, pl)])
            L.append(f"\n{ds}: ranking by page hit {' > '.join(rh)}; by Acc {' > '.join(ra)}.")
        sc = {(r["question_id"], r["pipeline"]): r["score"] for r in S}
        L.append("")
        for a, b in (("P3", "P2"), ("P3", "P2m"), ("P2", "P1"), ("B25", "P2")):
            dis = 0
            for qi, it in enumerate(items):
                dh = np.mean([by0[(qi, p)][a] - by0[(qi, p)][b] for p in it["evidence_pages"]])
                da = sc[(it["question_id"], a)] - sc[(it["question_id"], b)]
                dis += (dh > 0 and da < 0) or (dh < 0 and da > 0)
            L.append(f"- {a} vs {b}: questions where page hit and answer score move in opposite directions: {dis} / {len(items)}")
        na = [r for r in S if r["question_id"].startswith("MMNA_")]
        docs = {r["question_id"]: r["doc_id"] for r in na}
        L += ["", "## E1: unanswerable MMLongBench-Doc questions on the confirmatory documents", "",
              "| pipeline | n | correct refusal rate (95% doc bootstrap) |", "|---|---|---|"]
        ref = {}
        for pl in PIPES:
            rs = [r for r in na if r["pipeline"] == pl]
            ref[pl] = {r["question_id"]: float(r["refused"]) for r in rs}
            L.append(f"| {pl} | {len(rs)} | {fmt_rate(*boot_ci(list(ref[pl].values()), [docs[i] for i in ref[pl]]))} |")
        for a, b in (("P3", "P2"), ("P2m", "P2"), ("P3", "P2m")):
            ids = sorted(ref[a])
            L.append(f"- refusal {a} - {b}: {fmt_pp(*boot_ci([ref[a][i] - ref[b][i] for i in ids], [docs[i] for i in ids]))} pp")
        if scored_gpt_json != "-":
            G = json.load(open(scored_gpt_json, encoding="utf-8"))
            q = {(r["question_id"], r["pipeline"]): r for r in S}
            L += ["", "## Extraction consistency: Qwen3.5-9B vs auto/gpt-6.2-sol (stratified 200 rows)", "",
                  "| dataset | pipeline | n | same score | Acc Qwen - GPT (pp) |", "|---|---|---|---|---|"]
            for ds in DS:
                for pl in PIPES:
                    gs = [g for g in G if g["pipeline"] == pl and g["dataset"] == ds]
                    if gs:
                        same = np.mean([abs(q[(g["question_id"], pl)]["score"] - g["score"]) < 1e-9 for g in gs])
                        diff = np.mean([q[(g["question_id"], pl)]["score"] - g["score"] for g in gs])
                        L.append(f"| {ds} | {pl} | {len(gs)} | {same:.3f} | {100 * diff:+.1f} |")
    open(out_md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:8])
