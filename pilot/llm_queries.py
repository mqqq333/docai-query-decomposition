"""Pilot steps 3-5 (part 1, GPU): LLM sub-questions (P3) and matched paraphrases (P2m), practice docs only.

Model: Qwen/Qwen3.5-9B (Apache-2.0), pinned revision, vLLM, non-thinking mode.
Rep 0 = greedy (temperature 0), the pre-registered setting. Reps 1-2 = sampled (temperature 0.7,
top_p 0.8, top_k 20; the model card's non-thinking defaults) to see how much the queries vary.
k = number of sub-questions the decomposer returns (1-5); P2m asks for exactly k paraphrases in the same rep.

Usage: python llm_queries.py SAMPLES_JSON OUT_JSON
       python llm_queries.py LDU_SPLIT_JSON OUT_JSON items   (LongDocURL practice_items)
"""
import json
import re
import sys

from vllm import LLM, SamplingParams

from common import load_samples, parse_q, split_docs

MODEL = "Qwen/Qwen3.5-9B"
REVISION = "c202236235762e1c871ad0ccb60c8ee5ba337b9a"
MAX_SUB = 5

DECOMPOSE = (
    "Question about a long document:\n{q}\n\n"
    "Break this question into the smallest set of self-contained sub-questions whose answers are needed "
    "to answer it. Each sub-question should ask for one piece of information that could be found in one "
    "place in the document. If only one piece of information is needed, return one sub-question. "
    "Use at most 5. Do not answer the question. Output only a JSON list of strings."
)
PARAPHRASE = (
    "Question about a long document:\n{q}\n\n"
    "Write exactly {k} different paraphrases of this question. Each paraphrase must ask for exactly the "
    "same information as the original, as one complete question. Do not split it into parts, and do not "
    "add or drop details. Do not answer the question. Output only a JSON list of {k} strings."
)


def parse_list(text):
    m = re.search(r"\[.*\]", text, re.S)
    if not m:
        return None
    try:
        v = json.loads(m.group(0))
    except json.JSONDecodeError:
        return None
    if not isinstance(v, list) or not all(isinstance(s, str) and s.strip() for s in v):
        return None                                   # any invalid item -> whole list fails (review 2026-12-01)
    return [s.strip() for s in v] or None


def chat(llm, prompts, sp):
    msgs = [[{"role": "user", "content": p}] for p in prompts]
    outs = llm.chat(msgs, sp, chat_template_kwargs={"enable_thinking": False}, use_tqdm=False)
    return [o.outputs[0].text for o in outs]


def make_llm():
    return LLM(MODEL, revision=REVISION, max_model_len=4096, gpu_memory_utilization=0.92,
               limit_mm_per_prompt={"image": 0, "video": 0}, seed=0,
               max_num_seqs=64)  # L4: ~2.4 GB left for cache; default 256 exceeds the Mamba cache blocks


REPS = [SamplingParams(temperature=0.0, max_tokens=400)] + [
    SamplingParams(temperature=0.7, top_p=0.8, top_k=20, max_tokens=400, seed=s) for s in (1, 2)]


def gen_queries(llm, questions):
    """Per question: list of 3 reps {rep, temperature, k, subqs, paras, sub_ok, para_ok, raw_sub, raw_para}
    (rep 0 greedy = confirmatory; reps 1-2 sensitivity). Frozen prompts and parse rules (theory.md v1)."""
    out = [[] for _ in questions]
    for ri, sp in enumerate(REPS):
        dec = chat(llm, [DECOMPOSE.format(q=q) for q in questions], sp)
        subs = [(parse_list(t) or [])[:MAX_SUB] for t in dec]
        ks = [max(len(s), 1) for s in subs]
        par = chat(llm, [PARAPHRASE.format(q=q, k=k) for q, k in zip(questions, ks)], sp)
        paras = [parse_list(t) or [] for t in par]  # no truncation: len != k -> fallback downstream (review 2026-12-01)
        for o, s, p, k, rd, rp in zip(out, subs, paras, ks, dec, par):
            o.append({"rep": ri, "temperature": sp.temperature, "k": k, "subqs": s, "paras": p,
                      "sub_ok": bool(s), "para_ok": len(p) == k, "raw_sub": rd, "raw_para": rp})
        n_fail = sum(not s for s in subs) + sum(len(p) != k for p, k in zip(paras, ks))
        print(f"rep {ri}: parse failures {n_fail}; k distribution "
              f"{ {k: ks.count(k) for k in sorted(set(ks))} }", flush=True)
    return out


def main(samples_path, out_path, mode=""):
    if mode == "list":   # plain JSON list of {doc_id, question_id, question} (confirmatory items)
        qs = json.load(open(samples_path, encoding="utf-8"))
    elif mode == "items":  # LongDocURL: ldu_split.json practice_items (doc_id, question_id, question)
        qs = json.load(open(samples_path, encoding="utf-8"))["practice_items"]
    else:
        samples = load_samples(samples_path)
        _, practice = split_docs(samples)
        practice = set(practice)
        qs = [d for d in samples if d["doc_id"] in practice and parse_q(d)[0]]
    print("questions:", len(qs), flush=True)
    llm = make_llm()
    out = [{"doc_id": d["doc_id"], "question_id": d.get("question_id"), "question": d["question"], "reps": []}
           for d in qs]
    for o, reps in zip(out, gen_queries(llm, [d["question"] for d in qs])):
        o["reps"] = reps
    json.dump({"model": MODEL, "revision": REVISION, "items": out}, open(out_path, "w", encoding="utf-8"),
              ensure_ascii=False)


if __name__ == "__main__":
    main(*sys.argv[1:4])
