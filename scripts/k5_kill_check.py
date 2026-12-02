"""K5 kill experiment: evidence dispersion in MMLongBench-Doc metadata (no model runs)."""
import ast, json, sys
from collections import Counter

path = sys.argv[1]
data = json.load(open(path, encoding="utf-8"))
print("total questions:", len(data))
src_counter = Counter()
for d in data:
    for s in ast.literal_eval(d["evidence_sources"]):
        src_counter[s] += 1
print("source labels:", dict(src_counter))

TEXT_STRICT = {"Pure-text (Plain-text)", "Generalized-text (Layout)"}
TEXT_LENIENT = TEXT_STRICT | {"Table"}

def report(name, allowed):
    multi = []
    for d in data:
        pages = sorted(set(ast.literal_eval(d["evidence_pages"])))
        srcs = set(ast.literal_eval(d["evidence_sources"]))
        if len(pages) >= 2 and srcs and srcs <= allowed:
            multi.append((d, pages))
    spans = [p[-1] - p[0] for _, p in multi]
    n = len(multi)
    print(f"\n== {name}: answerable, >=2 evidence pages, sources within {sorted(allowed)}")
    print("n =", n, "| docs =", len({d['doc_id'] for d, _ in multi}))
    if not n:
        return
    two = [(d, p) for d, p in multi if len(p) == 2]
    for lo, hi in [(0, 1), (2, 4), (5, 9), (10, 19), (20, 10**6)]:
        k = sum(lo <= s <= hi for s in spans)
        print(f"  span {lo}-{hi if hi < 10**6 else 'inf'}: {k} ({k/n:.0%})")
    far = sum(s >= 5 for s in spans)
    print(f"  span>=5: {far}/{n} = {far/n:.0%}")
    s2 = [p[1] - p[0] for _, p in two]
    print(f"  exactly 2 pages: {len(two)}; near(<=2): {sum(x<=2 for x in s2)}; far(>=5): {sum(x>=5 for x in s2)}")
    print("  page-count distribution:", dict(sorted(Counter(len(p) for _, p in multi).items())))

report("STRICT text", TEXT_STRICT)
report("LENIENT text+table", TEXT_LENIENT)
una = sum(1 for d in data if not ast.literal_eval(d["evidence_pages"]))
print("\nunanswerable (no evidence pages):", una)
