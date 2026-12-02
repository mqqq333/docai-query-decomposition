"""Stage D reader + answer extraction through Magpie (user decision 2026-12-02: auto/deepseek-v4.1-flash, maximum
concurrency). Same frozen reader prompt and official extraction layouts as pilot/d_reader.py (pilot/d_prompts.py);
temperature 0 is sent (not verifiable that the provider applies it; no seed). Network-bound threads in one process.
Resumable: one JSON line per finished (question_id, pipeline) in OUT_JSONL; finished rows are skipped on restart.
Usage: python d_reader_api.py D_PAGES_JSON ITEMS_JSON[,ITEMS_JSON...] OUT_JSONL [MODEL] [THREADS] [LIMIT_QUESTIONS]"""
import json
import os
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pilot"))
from d_prompts import PAGE_WORDS, READ, extraction_messages, reader_prompt  # noqa: E402
from magpie_client import ask  # noqa: E402


def call(model, prompt, tries=9):
    for t in range(tries):
        try:
            text, served, usage = ask(model, prompt, temperature=0.0, timeout=300)
            if not (text or "").strip():   # review 2026-12-02: never checkpoint a blank answer
                raise RuntimeError("blank response")
            return text, served, usage
        except RuntimeError as e:
            err = str(e)
            time.sleep(min(60, 2 ** t) + random.random())
    raise RuntimeError(err)


def main(pages_json, items_jsons, out_jsonl, model="auto/deepseek-v4.1-flash", threads="6", limit_q="0"):
    D = json.load(open(pages_json, encoding="utf-8"))
    items = {}
    for f in items_jsons.split(","):
        items.update({i["question_id"]: i for i in json.load(open(f, encoding="utf-8"))})
    rows = D["rows"]
    if int(limit_q):   # pilot run: the first LIMIT_QUESTIONS questions in seeded random order, all their pipelines
        qids = sorted({r["question_id"] for r in rows})
        random.Random(20261202).shuffle(qids)
        keep = set(qids[:int(limit_q)])
        rows = [r for r in rows if r["question_id"] in keep]
    done = set()
    if os.path.exists(out_jsonl):
        for line in open(out_jsonl, encoding="utf-8"):
            if line.strip():
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:   # truncated last write from a killed run: redo that row
                    print("skipping unreadable checkpoint line", flush=True)
                    continue
                done.add((r["question_id"], r["pipeline"]))
    todo = [r for r in rows if (r["question_id"], r["pipeline"]) not in done]
    pm = open(os.path.join(HERE, "..", "pilot", "extract_prompt_mmlb.md"), encoding="utf-8").read()
    pl = open(os.path.join(HERE, "..", "pilot", "extract_prompt_ldu.md"), encoding="utf-8").read()
    print(f"model {model} threads {threads} rows {len(rows)} done {len(done)} todo {len(todo)} page_words {PAGE_WORDS}",
          flush=True)
    lock = threading.Lock()
    out = open(out_jsonl, "a", encoding="utf-8")
    t0, n_ok, n_fail, tok = time.time(), 0, 0, [0, 0]
    streak = [0]

    def one(r):
        q = items[r["question_id"]]["question"]
        prompt = reader_prompt(D["texts"], r, q)
        ans, served, u1 = call(model, prompt)
        ext, served2, u2 = call(model, extraction_messages(r["dataset"], q, ans, pm, pl))
        rec = {k: v for k, v in r.items() if k != "hits"}
        rec.update(response=ans, extracted=ext, served_model=[served, served2], prompt_words=len(prompt.split()),
                   usage=[{k: (u or {}).get(k) for k in ("input_tokens", "output_tokens")} for u in (u1, u2)])
        return rec

    with ThreadPoolExecutor(int(threads)) as ex:
        futs = {ex.submit(one, r): r for r in todo}
        for f in as_completed(futs):
            try:
                rec = f.result()
            except Exception as e:
                n_fail += 1; streak[0] += 1
                print("failed", futs[f]["question_id"], futs[f]["pipeline"], e, flush=True)
                if streak[0] >= 8:   # quota / outage: stop instead of burning through the queue; rerun resumes
                    print("ABORT: 8 consecutive failures", flush=True)
                    for x in futs:
                        x.cancel()
                    break
                continue
            streak[0] = 0
            with lock:
                out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
            n_ok += 1
            for u in rec["usage"]:
                tok[0] += u["input_tokens"] or 0; tok[1] += u["output_tokens"] or 0
            if n_ok % 100 == 0:
                el = time.time() - t0
                print(f"{n_ok}/{len(todo)} ok, {n_fail} failed, {el / 60:.1f} min, {n_ok / el * 60:.0f} rows/min, "
                      f"tokens in {tok[0]:,} out {tok[1]:,}", flush=True)
    out.close()
    print(f"finished: ok {n_ok}, failed {n_fail}, tokens in {tok[0]:,} out {tok[1]:,}, {(time.time() - t0) / 60:.1f} min",
          flush=True)
    return 4 if streak[0] >= 8 else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:7]))
