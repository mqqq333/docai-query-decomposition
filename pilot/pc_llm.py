"""Positive control, step 2 (Colab, Qwen3.5-9B, frozen settings). DEVIATION (see pc_pairs.py): first write one
factual question per page of each candidate pair (PAGE_Q, greedy; rejected if not a single question), then merge
the two into one natural question without explicit coordination, keep the first 40 passing candidates per class (near / far), then
generate sub-questions and paraphrases for them with the frozen gen_queries() (3 reps).
Usage: python pc_llm.py PC_PAIRS_JSON OUT_JSON
"""
import json
import sys

from llm_queries import MODEL, REVISION, chat, gen_queries, make_llm
from pc_filter import passes
from vllm import SamplingParams

N_PER_CLASS = 40
PAGE_Q = (
    "Here is the text of one page of a document.\n\n{text}\n\n"
    "Write ONE short factual question whose answer is stated on this page and nowhere else is needed. "
    "Use specific names or terms from the page so the question is unambiguous within the document, "
    "but do not copy a whole sentence. Do not answer it. Output only the question."
)
MERGE = (
    "Here are two questions about the same document.\n"
    "Question A: {q1}\nQuestion B: {q2}\n\n"
    "Write ONE natural question that can only be answered by finding the answers to both A and B. "
    "It must read as a single question, not as two questions joined together: do not use 'and also', "
    "'respectively', 'both', numbered or lettered parts, a semicolon, or more than one question mark. "
    "Do not answer it. Output only the question."
)
def main(pairs_json, out_json):
    pairs = json.load(open(pairs_json, encoding="utf-8"))
    llm = make_llm()
    sp = SamplingParams(temperature=0.0, max_tokens=200)
    pq = chat(llm, [PAGE_Q.format(text=p[k]["text"]) for p in pairs for k in ("p1", "p2")], sp)
    ok = []
    for i, p in enumerate(pairs):
        a, b = (t.strip().strip('"').strip() for t in pq[2 * i:2 * i + 2])
        p["q1"] = {"page": p["p1"]["page"], "question": a}
        p["q2"] = {"page": p["p2"]["page"], "question": b}
        if passes(a) and passes(b):
            ok.append(p)
    print("page questions ok", len(ok), "of", len(pairs), flush=True)
    pairs = ok
    texts = chat(llm, [MERGE.format(q1=p["q1"]["question"], q2=p["q2"]["question"]) for p in pairs], sp)
    kept = {"near": [], "far": []}
    for p, t in sorted(zip(pairs, texts), key=lambda z: (z[0]["cls"], z[0]["rank"])):
        q = t.strip().strip('"').strip()
        p["merged_raw"] = t
        if passes(q) and len(kept[p["cls"]]) < N_PER_CLASS:
            kept[p["cls"]].append(dict(p, question=q))
    items = kept["near"] + kept["far"]
    if any(len(v) < N_PER_CLASS for v in kept.values()):
        print("WARNING: fewer than", N_PER_CLASS, "passing questions in a class; pc_retrieval.py will not test",
              flush=True)
    print("kept per class", {k: len(v) for k, v in kept.items()}, "of candidates",
          {c: sum(p["cls"] == c for p in pairs) for c in kept}, flush=True)
    for i, (it, reps) in enumerate(zip(items, gen_queries(llm, [it["question"] for it in items]))):
        it["pc_id"], it["reps"] = i, reps
    json.dump({"model": MODEL, "revision": REVISION, "page_prompt": PAGE_Q, "merge_prompt": MERGE, "items": items},
              open(out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:3])
