"""Supplementary S4: one example per question type (MMLongBench-Doc; LongDocURL free / topic2title / summary2title /
summary2tab). Examples are drawn with a fixed seed, not chosen by result: among confirmatory items of the type with
2-3 evidence pages, a question no longer than the type's median question length and no generation fallback (rep 0),
one item is sampled. Shows question, reference answer, evidence pages, rep-0 sub-questions and paraphrases, and the
number of evidence pages in the top 5 under P2, P2m and P3.
Usage: python s4_examples.py CONF_ITEMS CONF_QUERIES CONF_HITS OUT_MD"""
import json
import random
import sys
from collections import defaultdict

SEED = 20261203
TYPES = [("MMLongBench-Doc：跨页问答", "MM"), ("LongDocURL：自由问答（free）", "free"),
         ("LongDocURL：按主题找章节标题（topic2title）", "topic2title"),
         ("LongDocURL：按摘要找章节标题（summary2title）", "summary2title"),
         ("LongDocURL：按摘要列出表名（summary2tab）", "summary2tab")]


def main(conf_items, conf_queries, conf_hits, out_md):
    items = json.load(open(conf_items, encoding="utf-8"))
    reps = {q["question_id"]: next(r for r in q["reps"] if r["rep"] == 0)
            for q in json.load(open(conf_queries, encoding="utf-8"))["items"]}
    hits = defaultdict(int)
    for h in json.load(open(conf_hits, encoding="utf-8")):
        if h["rep"] == 0 and h["pipeline"] in ("P2", "P2m", "P3"):
            hits[(h["question_id"], h["pipeline"])] += h["hit"]
    ok = lambda it: reps[it["question_id"]]["sub_ok"] and reps[it["question_id"]]["para_ok"]
    flat = lambda s: " ".join(str(s).split())
    rng = random.Random(SEED)
    out = []
    num = lambda xs: "；".join(f"({i}) {flat(s)}" for i, s in enumerate(xs, 1))
    for n, (label, prefix) in enumerate(TYPES, 1):
        of_type = [it for it in items if it["question_id"].split("_")[0] == prefix]
        med = sorted(len(it["question"]) for it in of_type)[len(of_type) // 2]
        pool = sorted((it for it in of_type if 2 <= it["n_ev"] <= 3 and len(it["question"]) <= med and ok(it)),
                      key=lambda it: it["question_id"])
        it = rng.choice(pool)
        r, q = reps[it["question_id"]], it["question_id"]
        ans = it["answer"] if isinstance(it["answer"], str) else json.dumps(it["answer"], ensure_ascii=False)
        out.append(f"#### S4.{n} {label}\n")
        out.append(f"- 题号：{q}（从 {len(pool)} 道候选题中抽取）")
        out.append(f"- 题目：{flat(it['question'])}")
        out.append(f"- 标准答案：{flat(ans)}")
        out.append(f"- 证据页：{', '.join(str(p) for p in it['evidence_pages'])}（全文 {it['doc_pages']} 页）")
        out.append(f"- 小问题（k = {r['k']}）：{num(r['subqs'])}")
        out.append(f"- 改写查询：{num(r['paras'])}")
        out.append(f"- 前 5 页命中的证据页数：P2 {hits[(q, 'P2')]}，P2m {hits[(q, 'P2m')]}，P3 {hits[(q, 'P3')]}"
                   f"（共 {it['n_ev']} 页）\n")
    open(out_md, "w", encoding="utf-8").write("\n".join(out))
    print("examples:", ", ".join(o.split("：")[1].split("（")[0] for o in out if o.startswith("- 题号")))


if __name__ == "__main__":
    main(*sys.argv[1:5])
