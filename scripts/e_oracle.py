"""Evidence-page upper bound: answer accuracy when the reader gets the gold evidence pages (pipeline ORACLE), compared
with the retrieval pipelines of the main run (same reader, prompt, extraction and official scorers).
Usage: python e_oracle.py merge ORACLE_JSONL OUT_JSON          (dedupe checkpoint lines, keep the first per question)
       python e_oracle.py analyse CONF_ITEMS SCORED_ORACLE SCORED_DS"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e_analysis import boot_ci, fmt_pp  # noqa: E402

PIPES = ("P1", "B25", "P2", "P2m", "P3")
REQUIRED = ("question_id", "dataset", "extracted")  # fields pilot/d_score.py reads from each answer row


def merge(jsonl, out_json):
    rows, seen, bad = [], set(), 0
    for raw in open(jsonl, "rb"):
        if not raw.strip():
            continue
        try:  # as d_reader_api.py on resume: skip malformed checkpoint lines (bad UTF-8, bad JSON, missing fields)
            r = json.loads(raw.decode("utf-8"))
            ok = isinstance(r, dict) and all(k in r for k in REQUIRED) \
                and isinstance(r["extracted"], str) and bool(r["extracted"].strip())
        except (UnicodeDecodeError, json.JSONDecodeError):
            ok = False
        if not ok:
            bad += 1
            continue
        if r["question_id"] not in seen:
            seen.add(r["question_id"])
            rows.append(r)
    json.dump({"meta": {"pipeline": "ORACLE", "source": jsonl}, "rows": rows}, open(out_json, "w", encoding="utf-8"),
              ensure_ascii=False)
    print("rows", len(rows), "malformed lines skipped", bad, "blank", sum(not (r.get("response") or "").strip() for r in rows))


def analyse(conf_items, scored_oracle, scored_ds):
    items = json.load(open(conf_items, encoding="utf-8"))
    sc = {(r["question_id"], r["pipeline"]): r["score"] for r in json.load(open(scored_ds, encoding="utf-8"))
          if r["pipeline"] in PIPES}
    orc = json.load(open(scored_oracle, encoding="utf-8"))
    bad = [r["question_id"] for r in orc if r["pipeline"] != "ORACLE"]
    if bad:
        raise ValueError(f"{len(bad)} rows in {scored_oracle} are not ORACLE rows")
    oracle = {r["question_id"]: r["score"] for r in orc}
    missing = [it["question_id"] for it in items if it["question_id"] not in oracle]
    if missing:
        raise ValueError(f"{len(missing)} items without an ORACLE score in {scored_oracle}")
    sc.update({(q, "ORACLE"): s for q, s in oracle.items()})
    print("fail to extract (ORACLE):", sum(r["pred"] == "Fail to extract" for r in orc))
    subsets = [("All", lambda it: True), ("MMLongBench-Doc", lambda it: it["dataset"] == "MMLongBench-Doc"),
               ("LongDocURL", lambda it: it["dataset"] == "LongDocURL"),
               ("<= 5 evidence pages", lambda it: len(set(it["evidence_pages"])) <= 5)]
    for name, keep in subsets:
        its = [it for it in items if keep(it)]
        if not its:
            print(f"{name} (n=0): skipped")
            continue
        acc = {pl: 100 * sum(sc[(it["question_id"], pl)] for it in its) / len(its) for pl in PIPES + ("ORACLE",)}
        print(f"{name} (n={len(its)}): " + "  ".join(f"{pl} {v:.1f}" for pl, v in acc.items()))
        for a, b in (("ORACLE", "P3"), ("ORACLE", "P2")):
            v = [sc[(it["question_id"], a)] - sc[(it["question_id"], b)] for it in its]
            print(f"   {a} - {b}: {fmt_pp(*boot_ci(v, [it['doc_id'] for it in its]))}")
        gap = acc["ORACLE"] - acc["P2"]
        if gap > 0:
            print(f"   share of the P2-to-ORACLE gap closed by P3: {(acc['P3'] - acc['P2']) / gap:.0%}")


if __name__ == "__main__":
    {"merge": merge, "analyse": analyse}[sys.argv[1]](*sys.argv[2:])
