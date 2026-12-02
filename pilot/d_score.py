"""Stage D: official answer scoring (theory.md "主指标": answer Acc/F1 secondary). Parses the extracted answers of
d_reader.py exactly as the official pipelines do and scores them with the official functions:
MMLongBench-Doc run_api.py @ d73f0dc: pred = extracted.split("Answer format:")[0].split("Extracted answer:")[1].strip();
  eval/eval_score.py::eval_score(answer, pred, answer_format) (a parse failure -> pred "Fail to extract", score 0).
LongDocURL eval/extract_concise_answer_from_vllm.py @ df8f044: <concise_answer> regex, eval() of the answer when it
  parses (lists), "Fail to extract" -> 0; utils/utils_score_v3.py::eval_score.
The official code calls eval() on model output; run this on the cluster, not on the home PC.
Usage: python d_score.py D_ANSWERS_JSON ITEMS_JSON[,ITEMS_JSON...] MMLB_EVAL_SCORE_PY LDU_UTILS_SCORE_PY OUT_JSON"""
import contextlib
import importlib.util
import io
import json
import re
import sys


def load_mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def mmlb_pred(ext):
    try:
        return ext.split("Answer format:")[0].split("Extracted answer:")[1].strip()
    except IndexError:
        return "Fail to extract"


def ldu_pred(ext):
    try:
        c = re.findall(r"<concise_answer>(.*?)</concise_answer>", ext, re.DOTALL)[0]
    except IndexError:
        return "Fail to extract"
    try:
        v = eval(c)   # official behaviour
        return list(v) if isinstance(v, set) else v
    except Exception:
        return c


def main(answers_json, items_jsons, mm_py, ldu_py, out_json):
    mm, ldu = load_mod("mmlb_eval", mm_py), load_mod("ldu_eval", ldu_py)
    items = {}
    for f in items_jsons.split(","):
        items.update({i["question_id"]: i for i in json.load(open(f, encoding="utf-8"))})
    rows = json.load(open(answers_json, encoding="utf-8"))["rows"]
    for r in rows:
        it = items[r["question_id"]]
        with contextlib.redirect_stdout(io.StringIO()):   # the official scorers print every comparison
            if r["dataset"] == "MMLongBench-Doc":
                pred = mmlb_pred(r["extracted"])
                score = 0.0 if pred == "Fail to extract" else float(mm.eval_score(it["answer"], pred, it["answer_format"]))
            else:
                pred = ldu_pred(r["extracted"])
                score = 0.0 if pred == "Fail to extract" else float(ldu.eval_score(it["answer"], pred, it["answer_format"]))
        r["pred"], r["score"] = pred if isinstance(pred, (str, int, float, list)) else str(pred), score
        r["refused"] = isinstance(pred, str) and pred.strip().lower() == "not answerable"
        r["answer"], r["answer_format"] = it["answer"], it["answer_format"]
    json.dump(rows, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, default=str)
    print("scored", len(rows), "fail to extract", sum(r["pred"] == "Fail to extract" for r in rows))


if __name__ == "__main__":
    main(*sys.argv[1:6])
