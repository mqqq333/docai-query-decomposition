"""Stage D (plan.md): reader answers and answer extraction, Qwen3.5-9B (non-thinking, greedy, seed 0), vLLM.
Reader input: the pipeline's top-5 pages (d_pages.py) in retrieval order, each page cut to PAGE_WORDS words; one fixed
prompt for both datasets (READ below, frozen before the run). Extraction: the official prompts and message layout
(MMLongBench-Doc eval/extract_answer.py @ d73f0dc: user = prompt, assistant = "\n\nQuestion:..\nAnalysis:..\n";
LongDocURL eval/extract_concise_answer_from_vllm.py @ df8f044: one user message = system prompt + prompt + question +
analysis), with Qwen3.5-9B in place of GPT-4o (theory.md "主指标"). Scoring is done separately (d_score.py).
Usage: python d_reader.py D_PAGES_JSON ITEMS_JSON[,ITEMS_JSON...] OUT_JSON"""
import json
import sys

from vllm import LLM, SamplingParams

from llm_queries import MODEL, REVISION

from d_prompts import PAGE_WORDS, READ, extraction_messages, reader_prompt


def main(pages_json, items_jsons, out_json):
    D = json.load(open(pages_json, encoding="utf-8"))
    items = {}
    for f in items_jsons.split(","):
        items.update({i["question_id"]: i for i in json.load(open(f, encoding="utf-8"))})
    rows = D["rows"]
    prompts = [reader_prompt(D["texts"], r, items[r["question_id"]]["question"]) for r in rows]
    llm = LLM(MODEL, revision=REVISION, max_model_len=16384, gpu_memory_utilization=0.90, seed=0,
              limit_mm_per_prompt={"image": 0, "video": 0}, max_num_seqs=64)
    kw = dict(chat_template_kwargs={"enable_thinking": False}, use_tqdm=True)
    outs = llm.chat([[{"role": "user", "content": p}] for p in prompts],
                    SamplingParams(temperature=0.0, max_tokens=768), **kw)
    resp = [o.outputs[0].text for o in outs]
    print("reader done", len(resp), flush=True)
    pm = open("extract_prompt_mmlb.md", encoding="utf-8").read()
    pl = open("extract_prompt_ldu.md", encoding="utf-8").read()
    msgs = [extraction_messages(r["dataset"], items[r["question_id"]]["question"], a, pm, pl) for r, a in zip(rows, resp)]
    ext = [o.outputs[0].text for o in llm.chat(msgs, SamplingParams(temperature=0.0, max_tokens=256), **kw)]
    out = [dict(r, response=a, extracted=e, prompt_words=len(p.split())) for r, a, e, p in zip(rows, resp, ext, prompts)]
    for r in out:
        r.pop("hits", None)
    json.dump({"model": MODEL, "revision": REVISION, "page_words": PAGE_WORDS, "read_prompt": READ, "rows": out},
              open(out_json, "w", encoding="utf-8"), ensure_ascii=False)
    print("extraction done", len(out), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
