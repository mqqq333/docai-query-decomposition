"""Positive control, step 3 (theory.md v1): P2 / P2m / P3 page hits on the synthetic two-page questions and the
pre-registered pass test: weighted mean of d = hit(P3) - hit(P2m) over all synthetic questions (weights 1/n_ev,
rep 0), one-sided WCR-t clustered by document (Rademacher, B = 9999), pass if p < .05.
Same retrieval settings as the confirmatory pipelines (bge-m3, structure chunks, page-level RRF, K = 5).
FUSION: rrf (pre-registered; failed, D10) or max (the one allowed fix, D11).
Usage: python pc_retrieval.py PC_QUERIES_JSON OUT_DIR FUSION
"""
import json
import os
import sys
from collections import defaultdict

import fitz
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from p6a_embed import RETRIEVER  # noqa: E402
from pc_filter import passes  # noqa: E402
from pins import load_st  # noqa: E402
from retrieval import FUSE, build_chunks  # noqa: E402
from wcr_analysis import wcr_mean, weights  # noqa: E402

B, SEED, N_PER_CLASS = 9999, 20261202, 40


def main(queries_json, out_dir, fusion):
    fuse = FUSE[fusion]
    os.makedirs(out_dir, exist_ok=True)
    items = json.load(open(queries_json, encoding="utf-8"))["items"]
    counts = {c: sum(i["cls"] == c for i in items) for c in ("near", "far")}
    if counts != {"near": N_PER_CLASS, "far": N_PER_CLASS}:   # pre-registered size: 40 + 40, else no test
        msg = f"# Positive control NOT TESTED: need {N_PER_CLASS} near + {N_PER_CLASS} far, got {counts}\n"
        open(os.path.join(out_dir, "pc_summary.md"), "w", encoding="utf-8").write(msg)
        sys.exit(msg)
    for i in items:   # the batch must satisfy the current filter (a rejected batch cannot be tested) and rep order
        assert passes(i["question"]) and passes(i["q1"]["question"]) and passes(i["q2"]["question"]), \
            f"pc_id {i['pc_id']} fails the current pc_filter"
        assert [r["rep"] for r in i["reps"]] == [0, 1, 2]
    retr = load_st(RETRIEVER)
    by_doc = defaultdict(list)
    for it in items:
        by_doc[(it["doc_id"], it["doc_path"])].append(it)
    hits, fallbacks = [], 0
    for (doc_id, path), its in sorted(by_doc.items()):
        doc = fitz.open(path)
        chunks = build_chunks(doc, "structure")
        c_emb = retr.encode([c["text"] for c in chunks], normalize_embeddings=True, batch_size=32)
        for it in its:
            ps = sorted({it["q1"]["page"], it["q2"]["page"]})
            q0 = retr.encode([it["question"]], normalize_embeddings=True)
            for r in it["reps"]:
                subqs, paras = r["subqs"], r["paras"]
                if not (1 <= len(subqs) == len(paras) == r["k"]):
                    fallbacks += 1
                    subqs = paras = []
                for pl, extra in (("P2", []), ("P2m", paras), ("P3", subqs)):
                    qe = np.vstack([q0] + ([retr.encode(extra, normalize_embeddings=True)] if extra else []))
                    got = fuse(qe, c_emb, chunks)
                    for p in ps:
                        hits.append({"pc_id": it["pc_id"], "cls": it["cls"], "dataset": it["dataset"],
                                     "doc_id": doc_id, "page": p, "n_ev": len(ps), "rep": r["rep"], "k": r["k"],
                                     "pipeline": pl, "hit": int(p in got)})
    json.dump(hits, open(os.path.join(out_dir, "pc_hits.json"), "w", encoding="utf-8"))

    by = defaultdict(dict)
    for h in hits:
        if h["rep"] == 0:
            by[(h["pc_id"], h["page"])][h["pipeline"]] = h
    keys = sorted(by)
    g_ids = {d: i for i, d in enumerate(sorted({by[k]["P2"]["doc_id"] for k in keys}))}
    d = np.array([by[k]["P3"]["hit"] - by[k]["P2m"]["hit"] for k in keys], float)
    w = np.array([1 / by[k]["P2"]["n_ev"] for k in keys])
    g = np.array([g_ids[by[k]["P2"]["doc_id"]] for k in keys])
    V = weights(np.random.default_rng(SEED), B, len(g_ids))
    p, mean, t = wcr_mean(d, w, g, 0.0, True, V)
    L = [f"# Positive control (theory.md v1): synthetic two-page questions, practice docs only; multi-query fusion: {fusion}\n",
         f"- {len(items)} questions ({sum(i['cls'] == 'near' for i in items)} near / "
         f"{sum(i['cls'] == 'far' for i in items)} far), {len(g_ids)} docs; parse-failure fallbacks "
         f"(question x rep): {fallbacks}",
         f"- **Pre-registered test (rep 0):** weighted mean d = hit(P3) - hit(P2m) = {mean:+.3f}, one-sided WCR-t "
         f"p = {p:.4f} (t = {t:.2f}, B = {B}) -> **{'PASS' if p < 0.05 else 'FAIL'}**\n",
         "| subset | rep | pages | P2 | P2m | P3 | P3 - P2m |", "|---|---|---|---|---|---|---|"]
    for cls in ("all", "near", "far"):
        for rep in (0, 1, 2):
            v = defaultdict(dict)
            for h in hits:
                if h["rep"] == rep and (cls == "all" or h["cls"] == cls):
                    v[(h["pc_id"], h["page"])][h["pipeline"]] = h["hit"]
            a = lambda pl: np.mean([x[pl] for x in v.values()])
            L.append(f"| {cls} | {rep} | {len(v)} | {a('P2'):.3f} | {a('P2m'):.3f} | {a('P3'):.3f} | "
                     f"{a('P3') - a('P2m'):+.3f} |")
    open(os.path.join(out_dir, "pc_summary.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
