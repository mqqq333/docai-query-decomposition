"""E5 (theory.md, exploratory): sub-questions from auto/gpt-6.2-sol (Magpie) for the confirmatory questions, rep 0
only, same DECOMPOSE prompt, parse_list and 5-item cap as P3 (pilot/llm_queries.py). No temperature is sent (GPT
decoding cannot be seeded; the served model is logged per call). Resumable: done question_ids in OUT are skipped.
Output: conf_queries-like {"model", "items": [{question_id, question, served_model, reps: [{rep: 0, k, subqs, raw_sub,
sub_ok}]}]}. Runs on the home PC (network only, <= 3 threads).
Usage: python e5_gpt.py CONF_ITEMS_JSON OUT_JSON"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pilot"))
import types  # noqa: E402
sys.modules.setdefault("vllm", types.SimpleNamespace(LLM=None, SamplingParams=lambda **k: None))  # prompts only, no vLLM
from llm_queries import DECOMPOSE, MAX_SUB, parse_list  # noqa: E402  (the frozen P3 prompt and parser)
from magpie_client import ask  # noqa: E402

MODEL = "auto/gpt-6.2-sol"


def one(it):
    for attempt in range(3):
        try:
            text, served, usage = ask(MODEL, DECOMPOSE.format(q=it["question"]))
            break
        except RuntimeError as e:
            err = str(e)
    else:
        return {"question_id": it["question_id"], "question": it["question"], "error": err}
    subs = (parse_list(text) or [])[:MAX_SUB]
    return {"question_id": it["question_id"], "question": it["question"], "served_model": served, "usage": usage,
            "reps": [{"rep": 0, "k": max(len(subs), 1), "subqs": subs, "raw_sub": text, "sub_ok": bool(subs)}]}


def main(items_json, out_json):
    items = json.load(open(items_json, encoding="utf-8"))
    done = {}
    if os.path.exists(out_json):
        done = {r["question_id"]: r for r in json.load(open(out_json, encoding="utf-8"))["items"] if "reps" in r}
    todo = [i for i in items if i["question_id"] not in done]
    print("todo", len(todo), "done", len(done), flush=True)
    with ThreadPoolExecutor(3) as ex:
        for n, r in enumerate(ex.map(one, todo)):
            if "reps" in r:
                done[r["question_id"]] = r
            else:
                print("failed", r["question_id"], r["error"], flush=True)
            if n % 50 == 0:
                print(n, flush=True)
                json.dump({"model": MODEL, "items": [done[i["question_id"]] for i in items if i["question_id"] in done]},
                          open(out_json, "w", encoding="utf-8"), ensure_ascii=False)
    out = [done[i["question_id"]] for i in items if i["question_id"] in done]
    json.dump({"model": MODEL, "items": out}, open(out_json, "w", encoding="utf-8"), ensure_ascii=False)
    print("items", len(out), "of", len(items), "parse failures", sum(not r["reps"][0]["sub_ok"] for r in out),
          "served models", sorted({str(r["served_model"]) for r in out}), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
