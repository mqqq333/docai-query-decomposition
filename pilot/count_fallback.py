"""Count confirmatory evidence pages where table masking leaves < MIN_CHARS (p6a falls back to full text).
Usage: python count_fallback.py SAMPLES_JSON DOCS_DIR"""
import os, sys
import fitz
from common import confirmatory_set, load_samples
from p1_textlayer import MIN_CHARS
import types
sys.modules.setdefault("torch", types.ModuleType("torch"))
st = types.ModuleType("sentence_transformers"); st.SentenceTransformer = None
sys.modules.setdefault("sentence_transformers", st)  # p6a imports them at top; not needed here
from p6a_embed import page_text_without_tables, usable

samples = load_samples(sys.argv[1]); docs = {}
pages = set(); fb = []; tabpages = 0
for d, ps, srcs in confirmatory_set(samples):
    doc = docs.setdefault(d["doc_id"], fitz.open(os.path.join(sys.argv[2], d["doc_id"])))
    if not all(usable(doc, p) for p in ps):
        continue
    for p in ps:
        if (d["doc_id"], p) in pages:
            continue
        pages.add((d["doc_id"], p)); page = doc[p - 1]
        try:
            has_tab = bool(page.find_tables().tables)
        except Exception:
            has_tab = False
        tabpages += has_tab
        if has_tab and page_text_without_tables(page) == " ".join(page.get_text("text").split()):
            fb.append((d["doc_id"], p))
print("unique evidence pages", len(pages), "with detected tables", tabpages, "fallback to full text", len(fb))
for x in fb: print(" ", x)
