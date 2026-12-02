"""Reviewer-requested sensitivity dump (analysis/review-astra-carbon-2026-12-02.md; exploratory, no API calls).

For both query arms (Qwen = pre-registered, DeepSeek = D13/D16) on the 927 confirmatory questions, same chunks and
retriever as conf_retrieval.py (bge-m3, structure chunks):
  lists: top-10 page lists for P2 (original question only), P2m (q0 + paraphrases), P3 (q0 + sub-questions) and
         P3s (sub-questions only, no q0); max fusion for reps 0-2, RRF for rep 0; P3s rep 0 only.
         Parse fallback (not 1 <= len(subqs) == len(paras) == k) -> P2m / P3 / P3s = P2, flagged (as conf_retrieval).
  pages: for every evidence page of every question (rep 0, non-fallback):
         bge: per query set (P2, P2m, P3, P3s) the page's best-chunk max-cosine score, its rank in the max-fusion
              ranking (None if no chunk covers it), the 5th-ranked page's score, and its mid-rank percentile among the
              question's non-evidence pages;
         e5: the frozen H3 relative measure (h3_pilot_rel: dsim_sub / dsim_para) plus alternatives for M1 -
              SD-standardised centring (sz_*), mid-rank percentile among non-evidence pages (pct_*), each for the
              max over sub-questions / paraphrases without q0 (as the frozen measure) and with q0 (suffix 0).
Usage: python sens_dump.py CONF_ITEMS_JSON QWEN_QUERIES_JSON DS_QUERIES_JSON OUT_JSON [MAX_DOCS]
"""
import json
import sys
from collections import defaultdict

import fitz
import numpy as np

from conf_retrieval import load
from h3_pilot import QPREFIX
from h3_pilot_rel import doc_matrix
from p6a_embed import RETRIEVER, X_MODELS
from pins import load_st
from retrieval import build_chunks, max_pages, rank_pages, rrf_pages

TOP = 10


def page_scores(chunk_scores, chunks):
    """Best-chunk score per page (a chunk spanning several pages counts for each)."""
    ps = {}
    for s, c in zip(chunk_scores, chunks):
        for p in c["pages"]:
            if s > ps.get(p, -np.inf):
                ps[p] = float(s)
    return ps


def midpct(x, ref):
    """Mid-rank percentile of x among the values in ref (0..1)."""
    ref = np.asarray(ref, dtype=float)
    return float(((ref < x).sum() + 0.5 * (ref == x).sum()) / len(ref)) if len(ref) else None


def bge_rows(S, sets, chunks, ev_pages, gold):
    """S: (n_chunks, n_queries) cosines; sets: name -> query column indices."""
    out = {p: {} for p in ev_pages}
    for name, cols in sets.items():
        cs = S[:, cols].max(1)
        ps = page_scores(cs, chunks)
        rank = rank_pages(np.argsort(-cs, kind="stable"), chunks, k=10 ** 9)   # = max_pages ordering
        pos = {p: i + 1 for i, p in enumerate(rank)}
        cut = ps[rank[4]] if len(rank) >= 5 else None
        non = [v for p, v in ps.items() if p not in gold]
        for p in ev_pages:
            s = ps.get(p)
            out[p][name] = {"score": s, "rank": pos.get(p), "cut5": cut,
                            "pct": midpct(s, non) if s is not None else None}
    return out


def e5_rows(e5, pages, E, elig, it, subqs, paras, gold, ev_pages):
    idx = {pg: j for j, pg in enumerate(pages)}
    non_ev = np.array([j for pg, j in idx.items() if pg not in gold and elig[j]], dtype=int)
    qs = [it["question"]] + subqs + paras
    S = e5.encode([QPREFIX + s for s in qs], normalize_embeddings=True) @ E.T
    Se = S[:, elig]
    if len(non_ev) == 0 or np.isclose(Se.max(1), Se.min(1), rtol=0, atol=1e-6).any():
        return {p: {"undefined": True} for p in ev_pages}
    Z = (S - Se.mean(1, keepdims=True)) / Se.std(1, keepdims=True)
    k = len(subqs)
    vec = {"0": Z[0], "sub": Z[1:1 + k].max(0), "para": Z[1 + k:].max(0),
           "sub0": Z[:1 + k].max(0), "para0": np.vstack([Z[:1], Z[1 + k:]]).max(0)}
    out = {}
    for p in ev_pages:
        if p not in idx:
            out[p] = {"undefined": True}
            continue
        j, r = idx[p], {}
        for name, m in vec.items():
            mn, sd = m[non_ev].mean(), m[non_ev].std()
            r["c_" + name] = float(m[j] - mn)                       # frozen centring (mean only)
            r["sz_" + name] = float((m[j] - mn) / sd) if sd > 0 else None
            r["pct_" + name] = midpct(m[j], m[non_ev])
        r["dsim_sub"], r["dsim_para"] = r["c_sub"] - r["c_0"], r["c_para"] - r["c_0"]   # = h3_pilot_rel
        out[p] = r
    return out


def main(items_json, qwen_q, ds_q, out_json, max_docs=None):
    arms = {"qwen": load(items_json, qwen_q), "ds": load(items_json, ds_q)}
    items = arms["qwen"]
    by_doc = defaultdict(list)
    for qi, it in enumerate(items):
        by_doc[(it["doc_id"], it["doc_path"])].append(qi)
    retr, e5 = load_st(RETRIEVER), load_st(X_MODELS["e5"][0])
    lists, prows = [], []
    docs = sorted(by_doc.items())[:int(max_docs) if max_docs else None]   # max_docs: smoke test only
    for n, ((doc_id, path), qis) in enumerate(docs):
        doc = fitz.open(path)
        ch = build_chunks(doc, "structure")
        emb = retr.encode([c["text"] for c in ch], normalize_embeddings=True, batch_size=32)
        gold_doc = {p for qi in qis for p in items[qi]["evidence_pages"]}
        pages, E, elig = doc_matrix(e5, doc, gold_doc)
        for qi in qis:
            it = items[qi]
            gold, ev = set(it["evidence_pages"]), it["evidence_pages"]
            base = {"qi": qi, "question_id": it["question_id"], "dataset": it["dataset"], "doc_id": doc_id}
            q0 = retr.encode([it["question"]], normalize_embeddings=True)
            lists.append(dict(base, arm="base", rep=0, fusion="max", pipeline="P2", k=0, fallback=False,
                              pages=max_pages(q0, emb, ch, k=TOP)))
            for arm, its in arms.items():
                assert its[qi]["question_id"] == it["question_id"]
                for r in its[qi]["reps"]:
                    fb = not (1 <= len(r["subqs"]) == len(r["paras"]) == r["k"])
                    subqs, paras = ([], []) if fb else (r["subqs"], r["paras"])
                    se = retr.encode(subqs, normalize_embeddings=True) if subqs else np.zeros((0, q0.shape[1]), q0.dtype)
                    pe = retr.encode(paras, normalize_embeddings=True) if paras else np.zeros((0, q0.shape[1]), q0.dtype)
                    qsets = {"P2m": np.vstack([q0, pe]), "P3": np.vstack([q0, se]), "P3s": se if subqs else q0}
                    for pl, qe in qsets.items():
                        if pl == "P3s" and r["rep"] != 0:
                            continue
                        for fu, f in (("max", max_pages), ("rrf", rrf_pages)):
                            if fu == "rrf" and r["rep"] != 0:
                                continue
                            lists.append(dict(base, arm=arm, rep=r["rep"], fusion=fu, pipeline=pl, k=r["k"],
                                              fallback=fb, pages=f(qe, emb, ch, k=TOP)))
                    if r["rep"] != 0 or fb:
                        continue
                    S = np.stack([emb @ q for q in np.vstack([q0, se, pe])], 1)   # (chunks, 1 + 2k); mat-vec as max_pages
                    k = len(subqs)
                    sets = {"P2": [0], "P3": list(range(0, 1 + k)), "P2m": [0] + list(range(1 + k, 1 + 2 * k)),
                            "P3s": list(range(1, 1 + k))}
                    b = bge_rows(S, sets, ch, ev, gold)
                    e = e5_rows(e5, pages, E, elig, it, subqs, paras, gold, ev)
                    prows += [dict(base, arm=arm, page=p, n_ev=it["n_ev"], k=k, bge=b[p], e5=e[p]) for p in ev]
        if n % 20 == 0:
            print("doc", n, "of", len(by_doc), flush=True)
    json.dump({"lists": lists, "pages": prows}, open(out_json, "w", encoding="utf-8"), allow_nan=False)
    print("lists", len(lists), "page rows", len(prows), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:6])
