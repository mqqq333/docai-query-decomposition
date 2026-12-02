"""Shared helpers for the theory-first pilot (Stage 4). No model calls here."""
import ast
import json

TEXT_SOURCES = {"Pure-text (Plain-text)", "Generalized-text (Layout)", "Table"}


def load_samples(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def parse_q(d):
    pages = sorted(set(ast.literal_eval(d["evidence_pages"])))
    srcs = set(ast.literal_eval(d["evidence_sources"]))
    return pages, srcs


def confirmatory_set(samples):
    """Answerable, >=2 distinct evidence pages, sources within TEXT_SOURCES (theory.md v0.3)."""
    out = []
    for d in samples:
        pages, srcs = parse_q(d)
        if len(pages) >= 2 and srcs and srcs <= TEXT_SOURCES:
            out.append((d, pages, srcs))
    return out


def split_docs(samples):
    """Confirmatory docs (never run pipelines on these during the pilot) vs practice docs."""
    conf_docs = {d["doc_id"] for d, _, _ in confirmatory_set(samples)}
    all_docs = {d["doc_id"] for d in samples}
    return sorted(conf_docs), sorted(all_docs - conf_docs)
