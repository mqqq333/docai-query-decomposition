"""Plan A (exploratory; user decision 2026-12-02): does giving the reader tables as Markdown (pilot/md_pages.py) change
answer accuracy? Retrieval is unchanged; only the page text of pages with a detected table changes.
build:   reader input for P2, P3 (DeepSeek queries) and ORACLE rows of the 927 confirmatory items whose input contains
         at least one page with a detected table (variant "md"), plus a seeded sample of rows whose input is unchanged
         (variant "control", same prompt as the main run: estimates run-to-run noise of the API reader).
analyse: accuracy per pipeline with the original page text vs with Markdown tables (unchanged rows keep their main-run
         score), paired differences with document-cluster bootstrap intervals, per subset; control flip rate.
Usage: python md_run.py build CONF_ITEMS MD_PAGES P2_PAGES P3_PAGES ORACLE_PAGES OUT_JSON [N_CONTROL]
       python md_run.py merge READER_JSONL OUT_JSON
       python md_run.py analyse CONF_ITEMS RUN_PAGES SCORED_MD SCORED_DS SCORED_ORACLE"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from e_analysis import boot_ci, fmt_pp  # noqa: E402
from e_oracle import REQUIRED  # noqa: E402

PIPES = ("P2", "P3", "ORACLE")


def build(conf_items, md_pages, p2_pages, p3_pages, oracle_pages, out_json, n_control="100"):
    qids = {i["question_id"] for i in json.load(open(conf_items, encoding="utf-8"))}
    md = json.load(open(md_pages, encoding="utf-8"))["md"]
    texts, rows = {}, []
    for f, pl in ((p2_pages, "P2"), (p3_pages, "P3"), (oracle_pages, "ORACLE")):
        D = json.load(open(f, encoding="utf-8"))
        got = [r for r in D["rows"] if r["pipeline"] == pl and r["question_id"] in qids]
        ids = [r["question_id"] for r in got]
        if len(ids) != len(set(ids)) or set(ids) != qids:
            raise ValueError(f"{f}: {pl} rows are not exactly one per confirmatory item")
        for r in got:
            keys = [f"{r['doc_id']}|{p}" for p in r["pages"]]
            for k in keys:
                if D["texts"].get(k) is None:
                    raise ValueError(f"{f}: no text for {k}")
                old = texts.setdefault(k, D["texts"][k])
                if old != D["texts"][k]:
                    raise ValueError(f"page text differs between inputs: {k}")
            rows.append({k: v for k, v in r.items() if k != "hits"} | {"n_md": sum(k in md for k in keys)})
    changed = [r for r in rows if r["n_md"]]
    rest = [r for r in rows if not r["n_md"]]
    random.Random(20261202).shuffle(rest)
    control = rest[:int(n_control)]
    out_rows = [r | {"variant": "md"} for r in changed] + [r | {"variant": "control"} for r in control]
    out_texts = {k: md.get(k, t) for k, t in texts.items()}
    json.dump({"rows": out_rows, "texts": out_texts}, open(out_json, "w", encoding="utf-8"), ensure_ascii=False)
    for pl in PIPES:
        n = sum(r["pipeline"] == pl for r in changed)
        print(f"{pl}: {n} of {len(qids)} rows have a Markdown page")
    print("md rows", len(changed), "control rows", len(control), "md pages used", sum(k in md for k in texts))


def merge(jsonl, out_json):
    """Keep the first valid row per (question_id, pipeline): a row is md or control, never both (build)."""
    rows, seen, bad = [], set(), 0
    for raw in open(jsonl, "rb"):
        if not raw.strip():
            continue
        try:
            r = json.loads(raw.decode("utf-8"))
            ok = isinstance(r, dict) and all(k in r for k in REQUIRED + ("pipeline", "variant")) \
                and isinstance(r["question_id"], str) and bool(r["question_id"].strip()) and r["pipeline"] in PIPES \
                and r["dataset"] in ("MMLongBench-Doc", "LongDocURL") \
                and r["variant"] in ("md", "control") \
                and isinstance(r["extracted"], str) and bool(r["extracted"].strip())
        except (UnicodeDecodeError, json.JSONDecodeError):
            ok = False
        if not ok:
            bad += 1
            continue
        if (r["question_id"], r["pipeline"]) not in seen:
            seen.add((r["question_id"], r["pipeline"]))
            rows.append(r)
    json.dump({"meta": {"run": "md", "source": jsonl}, "rows": rows}, open(out_json, "w", encoding="utf-8"),
              ensure_ascii=False)
    print("rows", len(rows), "malformed lines skipped", bad)


def analyse(conf_items, run_pages, scored_md, scored_ds, scored_oracle):
    items = json.load(open(conf_items, encoding="utf-8"))
    base = {(r["question_id"], r["pipeline"]): r["score"] for r in json.load(open(scored_ds, encoding="utf-8"))
            if r["pipeline"] in ("P2", "P3")}
    base.update({(r["question_id"], "ORACLE"): r["score"] for r in json.load(open(scored_oracle, encoding="utf-8"))
                 if r["pipeline"] == "ORACLE"})
    want = {(r["question_id"], r["pipeline"], r["variant"]) for r in json.load(open(run_pages, encoding="utf-8"))["rows"]}
    new, ds_of = {}, {it["question_id"]: it["dataset"] for it in items}
    for r in json.load(open(scored_md, encoding="utf-8")):
        if r["dataset"] != ds_of.get(r["question_id"]):
            raise ValueError(f"scored row {r['question_id']} has dataset {r['dataset']!r}")
        key = (r["question_id"], r["pipeline"], r["variant"])
        if key not in want or key in new:
            raise ValueError(f"unexpected or duplicate scored row {key}")
        new[key] = r["score"]
    if set(new) != want:
        raise ValueError(f"{len(want - set(new))} rows of the run have no score")
    ctl = [(base[(q, pl)], s) for (q, pl, v), s in new.items() if v == "control"]
    print(f"control (unchanged prompt, rerun): {len(ctl)} rows, score changed in {sum(a != b for a, b in ctl)}, "
          f"accuracy {100 * sum(a for a, _ in ctl) / max(1, len(ctl)):.1f} -> {100 * sum(b for _, b in ctl) / max(1, len(ctl)):.1f}")
    s2t = lambda it: it["question_id"].startswith("summary2tab")
    subsets = [("All", lambda it: True), ("MMLongBench-Doc", lambda it: it["dataset"] == "MMLongBench-Doc"),
               ("LongDocURL", lambda it: it["dataset"] == "LongDocURL"), ("table", lambda it: it["has_table"]),
               ("non-table", lambda it: not it["has_table"]), ("table, list-tables type", lambda it: s2t(it)),
               ("table, other", lambda it: it["has_table"] and not s2t(it))]
    for pl in PIPES:
        md_s = lambda q: new.get((q, pl, "md"), base[(q, pl)])
        print(f"\n{pl}: rows with a Markdown page {sum(1 for (q, p, v) in new if p == pl and v == 'md')}")
        for name, keep in subsets:
            its = [it for it in items if keep(it)]
            if not its:
                continue
            a = [base[(it["question_id"], pl)] for it in its]
            b = [md_s(it["question_id"]) for it in its]
            ci = fmt_pp(*boot_ci([y - x for x, y in zip(a, b)], [it["doc_id"] for it in its]))
            print(f"  {name} (n={len(its)}): text {100 * sum(a) / len(a):.1f} -> Markdown {100 * sum(b) / len(b):.1f}"
                  f"  diff {ci}")


if __name__ == "__main__":
    {"build": build, "merge": merge, "analyse": analyse}[sys.argv[1]](*sys.argv[2:])
