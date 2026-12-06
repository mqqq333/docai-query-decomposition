"""Exploratory arm (not pre-registered, added 2026-12-04): larger open decomposer, Qwen3.5-27B-FP8 (Apache-2.0),
pinned revision, vLLM, non-thinking mode, Colab H100. Addresses report §4 "分解是否充分" (473 / 927 questions got k = 1).

Three conditions for the number of sub-questions k (one output file each, same format as llm_queries.py, so
conf_retrieval.py / conf_h3.py run unchanged):
  auto  frozen DECOMPOSE prompt (model decides k, 1-5)          -> only the decomposer size changes
  min2  same prompt, but "at least 2 and at most 5"             -> forced decomposition
  gold  same prompt, but "exactly n" with n = min(n_ev, 5)      -> uses gold evidence count: an upper bound, not a method
P2m paraphrases are matched to the k the decomposer actually returned, as in llm_queries.py. Same 3 reps
(rep 0 greedy = main, reps 1-2 sampled), parse rules and MAX_SUB as llm_queries.py.

Usage: python llm_queries_big.py CONF_ITEMS_JSON OUT_DIR [LIMIT] [CONDITIONS]
       LIMIT 0 = all items; CONDITIONS comma list, default auto,min2,gold. Writes OUT_DIR/conf_queries_<cond>.json"""
import json
import os
import sys

from vllm import LLM

import llm_queries as L

MODEL = "Qwen/Qwen3.5-27B-FP8"
REVISION = "97f5941bf617e31c5e237364a8602ce3f03a551a"

_FREE = "If only one piece of information is needed, return one sub-question. Use at most 5."
assert L.DECOMPOSE.count(_FREE) == 1
PROMPTS = {
    "auto": L.DECOMPOSE,
    "min2": L.DECOMPOSE.replace(_FREE, "Return at least 2 and at most 5 sub-questions."),
    "gold": L.DECOMPOSE.replace(_FREE, "Return exactly {n} sub-questions."),
}


def gen_queries(llm, items, c):
    """Like llm_queries.gen_queries, with the decomposition prompt of condition c."""
    template = PROMPTS[c]
    out = [[] for _ in items]
    qs = [it["question"] for it in items]
    for ri, sp in enumerate(L.REPS):
        dec = L.chat(llm, [template.format(q=it["question"], n=min(it["n_ev"], L.MAX_SUB)) for it in items], sp)
        subs = [(L.parse_list(t) or [])[:L.MAX_SUB] for t in dec]
        ks = [max(len(s), 1) for s in subs]
        par = L.chat(llm, [L.PARAPHRASE.format(q=q, k=k) for q, k in zip(qs, ks)], sp)
        paras = [L.parse_list(t) or [] for t in par]
        # k_ok: did the decomposer follow the condition's count (auto: any 1-5; min2: >= 2; gold: == min(n_ev, 5))?
        # Non-compliant reps are kept as generated (same handling as the frozen arms) and reported, not retried.
        k_ok = [bool(s) and (c == "auto" or (c == "min2" and len(s) >= 2) or
                             (c == "gold" and len(s) == min(it["n_ev"], L.MAX_SUB)))
                for s, it in zip(subs, items)]
        for o, s, p, k, ok, rd, rp in zip(out, subs, paras, ks, k_ok, dec, par):
            o.append({"rep": ri, "temperature": sp.temperature, "k": k, "subqs": s, "paras": p,
                      "sub_ok": bool(s), "para_ok": len(p) == k, "k_ok": ok, "raw_sub": rd, "raw_para": rp})
        n_fail = sum(not s for s in subs) + sum(len(p) != k for p, k in zip(paras, ks))
        print(f"rep {ri}: parse failures {n_fail}; count compliance {sum(k_ok)}/{len(k_ok)}; k distribution "
              f"{ {k: ks.count(k) for k in sorted(set(ks))} }", flush=True)
    return out


def main(items_path, out_dir, limit="0", conds="auto,min2,gold"):
    items = json.load(open(items_path, encoding="utf-8"))
    if int(limit):
        items = items[:int(limit)]
    conds = conds.split(",")
    assert all(c in PROMPTS for c in conds), conds
    print("questions:", len(items), "conditions:", conds, flush=True)
    os.makedirs(out_dir, exist_ok=True)
    llm = LLM(MODEL, revision=REVISION, max_model_len=4096, gpu_memory_utilization=0.90,
              limit_mm_per_prompt={"image": 0, "video": 0}, seed=0, max_num_seqs=128)
    for c in conds:
        print("== condition", c, flush=True)
        out = [{"doc_id": d["doc_id"], "question_id": d.get("question_id"), "question": d["question"],
                "reps": reps} for d, reps in zip(items, gen_queries(llm, items, c))]
        json.dump({"model": MODEL, "revision": REVISION, "condition": c, "prompt": PROMPTS[c], "items": out},
                  open(os.path.join(out_dir, f"conf_queries_{c}.json"), "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main(*sys.argv[1:5])
