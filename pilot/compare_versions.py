"""Compare MMLongBench-Doc GitHub samples.json (1,082) with the HF parquet (1,091).

Usage: python compare_versions.py GITHUB_JSON HF_PARQUET OUT_MD
Matches questions on (doc_id, question); reports added/removed/changed items and the effect on the
confirmatory set (answerable, >=2 distinct evidence pages, text-only sources).
"""
import json
import sys

import pyarrow.parquet as pq

from common import confirmatory_set

FIELDS = ("answer", "evidence_pages", "evidence_sources", "answer_format", "doc_type")


def key(d):
    return (d["doc_id"], " ".join(str(d["question"]).split()))


def main(gh_path, hf_path, out_md):
    gh = json.load(open(gh_path, encoding="utf-8"))
    hf = [{k: (str(v) if k in ("evidence_pages", "evidence_sources") else v) for k, v in r.items()}
          for r in pq.read_table(hf_path).to_pylist()]
    G, H = {key(d): d for d in gh}, {key(d): d for d in hf}
    only_g, only_h = sorted(set(G) - set(H)), sorted(set(H) - set(G))
    changed = {f: [k for k in set(G) & set(H) if str(G[k].get(f)) != str(H[k].get(f))] for f in FIELDS}
    cg = {key(d) for d, _, _ in confirmatory_set(gh)}
    ch = {key(d) for d, _, _ in confirmatory_set(hf)}
    L = ["# MMLongBench-Doc: GitHub vs HF\n",
         f"- GitHub {len(gh)} items ({len(G)} unique keys); HF {len(hf)} items ({len(H)} unique keys); HF columns: {sorted(hf[0])}",
         f"- Only in GitHub: {len(only_g)}; only in HF: {len(only_h)}",
         *[f"- Changed `{f}` on shared items: {len(v)}" for f, v in changed.items()],
         f"- Confirmatory set: GitHub {len(cg)}, HF {len(ch)}, shared {len(cg & ch)}; "
         f"only GitHub {len(cg - ch)}, only HF {len(ch - cg)}\n",
         "## Examples"]
    for k in only_h[:5]:
        L.append(f"- only HF: {k[0]} | {k[1][:90]} | pages {H[k]['evidence_pages']} | src {H[k]['evidence_sources']}")
    for k in only_g[:5]:
        L.append(f"- only GitHub: {k[0]} | {k[1][:90]}")
    for f in ("evidence_pages", "evidence_sources", "answer"):
        for k in changed[f][:3]:
            L.append(f"- `{f}` changed: {k[0]} | {k[1][:70]} | GH {G[k][f]!r} -> HF {H[k][f]!r}")
    for k in sorted(cg ^ ch)[:10]:
        L.append(f"- confirmatory differs: {k[0]} | {k[1][:80]} | in {'GH' if k in cg else 'HF'}")
    open(out_md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:4])
