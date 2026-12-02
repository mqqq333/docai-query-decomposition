"""Per-question page-shift diagnosis for LongDocURL (short answers, eligible questions)."""
import glob, json, os, re, sys
from collections import Counter
import fitz
TEXTLIKE = {"Text", "Layout", "Table"}


def safe_label(page):
    try:
        return page.get_label()
    except Exception:
        return ""

norm = lambda s: re.sub(r"\s+", " ", str(s).lower()).strip()
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
paths = {os.path.basename(p)[:-4]: p for p in glob.glob(os.path.join(sys.argv[2], "**", "*.pdf"), recursive=True)}
elig = [r for r in rows if r["answer_format"] != "None" and len(set(r["evidence_pages"])) >= 2
        and r["evidence_sources"] and set(r["evidence_sources"]) <= TEXTLIKE]
cls, per_page, ex = Counter(), Counter(), []
docs = {}
for r in elig:
    a = norm(r["answer"])
    if not (3 <= len(a) and len(a.split()) <= 6 and not re.fullmatch(r"[\d.,%\- ]+", a)):
        continue
    doc = docs.setdefault(r["doc_no"], fitz.open(paths[r["doc_no"]]))
    pages = sorted(set(r["evidence_pages"]))
    on = lambda p: 1 <= p <= doc.page_count and a in norm(doc[p - 1].get_text("text"))
    f0 = any(on(p) for p in pages); fm = any(on(p - 1) for p in pages); fp = any(on(p + 1) for p in pages)
    cls[(f0, fm, fp)] += 1
    for p in pages:  # page-level: is the answer on p, or only on p-1?
        per_page["on p"] += on(p); per_page["only on p-1"] += (not on(p)) and on(p - 1)
    if not f0 and fm and len(ex) < 6:
        ex.append((r["question_id"], a, pages, doc.page_count, [safe_label(doc[p-1]) for p in pages]))
print("classes (on p, on p-1, on p+1):", sorted(cls.items(), key=lambda kv: -kv[1]))
print("page level:", dict(per_page))
def safe_label(page):
    try:
        return page.get_label()
    except Exception:
        return ""
print("docs with page labels:", sum(any(safe_label(doc[i]) for i in range(doc.page_count)) for doc in docs.values()), "of", len(docs))
for e in ex: print(" example only p-1:", e)
