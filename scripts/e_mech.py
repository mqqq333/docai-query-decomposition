"""D15 mechanism checks M1-M4 (exploratory; definitions fixed in experiments/theory.md D15 before the DeepSeek arm ran).
Doc-cluster bootstrap 95% percentile intervals (B = 1999, seed 20261202); questions / pages where P3 or P2m fell back excluded.
Usage: python e_mech.py CONF_ITEMS_JSON H3_REL_JSON D_PAGES_JSON"""
import json
import sys
from collections import defaultdict

import numpy as np

from e_analysis import SEED

B = 1999


def boot(stat, units, docs):
    """stat(list_of_units) -> float; resample documents with replacement."""
    by = defaultdict(list)
    for u, d in zip(units, docs):
        by[d].append(u)
    ud = sorted(by)
    rng = np.random.default_rng(SEED)
    bs = [stat([u for j in rng.integers(0, len(ud), len(ud)) for u in by[ud[j]]]) for _ in range(B)]
    lo, hi = np.quantile(bs, [0.025, 0.975])
    return stat(units), float(lo), float(hi)


def main(items_json, rel_json, pages_json):
    items = {it["question_id"]: it for it in json.load(open(items_json, encoding="utf-8"))}
    rel = [r for r in json.load(open(rel_json, encoding="utf-8")) if not r["fallback"]]
    out = []
    # M1: equal closeness (|dsim_sub - dsim_para| <= 0.2), recovery P3 - P2m on P2-missed evidence pages
    m1 = [r for r in rel if abs(r["dsim_sub"] - r["dsim_para"]) <= 0.2]
    m, lo, hi = boot(lambda u: np.mean([r["rec_P3"] - r["rec_P2m"] for r in u]), m1, [r["doc_id"] for r in m1])
    out.append(f"M1 rec_P3 - rec_P2m at |dsub-dpara|<=0.2: {100*m:+.1f} pp [{100*lo:+.1f}, {100*hi:+.1f}] ({len(m1)} pages; "
               f"P3 {100*np.mean([r['rec_P3'] for r in m1]):.1f}%, P2m {100*np.mean([r['rec_P2m'] for r in m1]):.1f}%)")
    # M2 / M3: top-5 overlap with P2 on confirmatory questions
    D = json.load(open(pages_json, encoding="utf-8"))
    by = defaultdict(dict)
    for r in D["rows"]:
        if r["question_id"] in items:
            by[r["question_id"]][r["pipeline"]] = r
    keep = [q for q, v in by.items() if not v["P3"]["fallback"] and not v["P2m"]["fallback"]]
    docs = [items[q]["doc_id"] for q in keep]
    shared = lambda q, pl: len(set(by[q][pl]["pages"]) & set(by[q]["P2"]["pages"]))
    m, lo, hi = boot(lambda u: np.mean([shared(q, "P2m") - shared(q, "P3") for q in u]), keep, docs)
    out.append(f"M2 shared(P2m,P2) - shared(P3,P2): {m:+.2f} [{lo:+.2f}, {hi:+.2f}] ({len(keep)} questions)")

    def share(u, pl):
        new = [set(by[q][pl]["pages"]) - set(by[q]["P2"]["pages"]) for q in u]
        ev = sum(len(n & set(items[q]["evidence_pages"])) for n, q in zip(new, u))
        return ev / max(sum(len(n) for n in new), 1)
    m, lo, hi = boot(lambda u: share(u, "P3") - share(u, "P2m"), keep, docs)
    out.append(f"M3 evidence share of new pages P3 - P2m: {m:+.3f} [{lo:+.3f}, {hi:+.3f}] "
               f"(P3 {share(keep, 'P3'):.3f}, P2m {share(keep, 'P2m'):.3f})")
    # M4a: corr(question X, dsim_sub) over missed pages; M4b: P3 recovery in low vs high X tercile
    X = lambda r: items[r["question_id"]]["X_e5"]
    m, lo, hi = boot(lambda u: float(np.corrcoef([X(r) for r in u], [r["dsim_sub"] for r in u])[0, 1]),
                     rel, [r["doc_id"] for r in rel])
    out.append(f"M4a r(X, dsim_sub): {m:+.3f} [{lo:+.3f}, {hi:+.3f}] ({len(rel)} pages)")
    t1, t2 = np.quantile([it["X_e5"] for it in items.values()], [1 / 3, 2 / 3])
    terc = lambda r: 0 if X(r) <= t1 else (1 if X(r) <= t2 else 2)
    rec = [np.mean([r["rec_P3"] for r in rel if terc(r) == t]) for t in range(3)]
    out.append(f"M4b P3 recovery by X tercile low/mid/high: {100*rec[0]:.1f} / {100*rec[1]:.1f} / {100*rec[2]:.1f}%; "
               f"|high - low| = {100*abs(rec[2] - rec[0]):.1f} pp (criterion < 3)")
    print("\n".join(out))


if __name__ == "__main__":
    main(*sys.argv[1:4])
