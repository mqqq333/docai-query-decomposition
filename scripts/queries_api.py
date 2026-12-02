"""DeepSeek arm (user decision 2026-12-02): P3 sub-questions and P2m paraphrases from auto/deepseek-v4.1-flash via
Magpie, with the frozen DECOMPOSE / PARAPHRASE prompts, parse_list, 5-item cap and k rule of pilot/llm_queries.py.
Rep 0 sends temperature 0, reps 1-2 temperature 0.7 (top_p / top_k / seed cannot be set; whether the provider applies
the temperature cannot be verified). Output keeps every input item field and replaces "reps", so it drops in for
conf_queries.json / d_na_queries.json / pc_queries.json. Resumable via OUT_JSON + ".partial.jsonl".
Usage: python queries_api.py IN_JSON OUT_JSON [MODEL] [THREADS]
IN_JSON: a JSON list of items or {"items": [...]}; each item needs "question" and "question_id" or "pc_id"."""
import json
import os
import random
import sys
import time
import types
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pilot"))
sys.modules.setdefault("vllm", types.SimpleNamespace(LLM=None, SamplingParams=lambda **k: None))  # prompts only
from llm_queries import DECOMPOSE, MAX_SUB, PARAPHRASE, parse_list  # noqa: E402
from magpie_client import ask  # noqa: E402

TEMPS = (0.0, 0.7, 0.7)


def call(model, prompt, temperature, tries=9):
    for t in range(tries):
        try:
            text, served, usage = ask(model, prompt, temperature=temperature, timeout=180)
            if not (text or "").strip():   # review 2026-12-02: never checkpoint a blank answer
                raise RuntimeError("blank response")
            return text, served, usage
        except RuntimeError as e:
            err = str(e)
            time.sleep(min(60, 2 ** t) + random.random())
    raise RuntimeError(err)


def key(it):
    return str(it.get("question_id", it.get("pc_id")))


def gen(model, q):
    reps, served = [], set()
    for ri, temp in enumerate(TEMPS):
        rd, s1, _ = call(model, DECOMPOSE.format(q=q), temp)
        subs = (parse_list(rd) or [])[:MAX_SUB]
        k = max(len(subs), 1)
        rp, s2, _ = call(model, PARAPHRASE.format(q=q, k=k), temp)
        paras = parse_list(rp) or []
        served |= {s1, s2}
        reps.append({"rep": ri, "temperature": temp, "k": k, "subqs": subs, "paras": paras, "sub_ok": bool(subs),
                     "para_ok": len(paras) == k, "raw_sub": rd, "raw_para": rp})
    return reps, sorted(map(str, served))


def main(in_json, out_json, model="auto/deepseek-v4.1-flash", threads="6"):
    src = json.load(open(in_json, encoding="utf-8"))
    meta = {k: v for k, v in src.items() if k != "items"} if isinstance(src, dict) else {}
    items = src["items"] if isinstance(src, dict) else src
    part = out_json + ".partial.jsonl"
    done = {}
    if os.path.exists(part):
        for line in open(part, encoding="utf-8"):
            if line.strip():
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:   # truncated last write from a killed run: redo that row
                    print("skipping unreadable checkpoint line", flush=True)
                    continue
                done[r["key"]] = r
    todo = [it for it in items if key(it) not in done]
    print(f"model {model} items {len(items)} done {len(done)} todo {len(todo)}", flush=True)
    t0 = time.time()
    with open(part, "a", encoding="utf-8") as f, ThreadPoolExecutor(int(threads)) as ex:
        futs = {ex.submit(gen, model, it["question"]): it for it in todo}
        for n, fu in enumerate(as_completed(futs), 1):
            it = futs[fu]
            try:
                reps, served = fu.result()
            except Exception as e:
                print("failed", key(it), e, flush=True)
                continue
            r = {"key": key(it), "reps": reps, "served_model": served}
            done[r["key"]] = r
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            if n % 100 == 0:
                print(f"{n}/{len(todo)} {(time.time() - t0) / 60:.1f} min", flush=True)
    missing = [key(it) for it in items if key(it) not in done]
    if missing:
        print("NOT WRITTEN: missing", len(missing), "items; rerun to resume", flush=True)
        return
    out = [dict(it, reps=done[key(it)]["reps"], served_model=done[key(it)]["served_model"]) for it in items]
    meta.update(model=model, revision=None, temperatures=TEMPS, items=out)
    json.dump(meta, open(out_json, "w", encoding="utf-8"), ensure_ascii=False)
    for ri in range(3):
        ks = [o["reps"][ri]["k"] for o in out]
        print(f"rep {ri}: sub parse failures {sum(not o['reps'][ri]['sub_ok'] for o in out)}, para failures "
              f"{sum(not o['reps'][ri]['para_ok'] for o in out)}, k {dict(sorted((k, ks.count(k)) for k in set(ks)))}")
    print("served models", sorted({s for o in out for s in o["served_model"]}), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
