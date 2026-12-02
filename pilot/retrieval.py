"""Single-query dense page retrieval shared by the pilot and later pipelines.

Pre-specified (theory.md v0.3): pages are ranked by the rank of their best chunk; a chunk spanning
several pages contributes each of them; the top K = 5 distinct pages are retrieved.
Structure chunks are embedded with their section-heading prefix ("heading: text").
"""
import re
from collections import Counter
from fractions import Fraction

import numpy as np

from chunking import fixed_chunks, mark_headings, read_lines, structure_chunks, word_stream

K_PAGES = 5


def build_chunks(doc, kind):
    """Return list of dict(text, pages) for kind in {"fixed", "structure"}."""
    lines = read_lines(doc)
    mark_headings(lines, [t[1] for t in doc.get_toc()])
    words, wpages = word_stream(lines)
    if kind == "fixed":
        spans = [(s, e, "") for s, e in fixed_chunks(len(words))]
    else:
        spans = structure_chunks(lines)
    out = []
    for s, e, head in spans:
        body = " ".join(words[s:e])
        text = f"{head}: {body}" if head else body
        pages = sorted(set(wpages[s:e]), key=wpages[s:e].index)
        out.append({"text": text, "pages": pages})
    return out


def rank_pages(chunk_order, chunks, k=K_PAGES):
    pages = []
    for ci in chunk_order:
        for p in chunks[ci]["pages"]:
            if p not in pages:
                pages.append(p)
                if len(pages) == k:
                    return pages
    return pages


def retrieve_pages(q_emb, chunk_embs, chunks, k=K_PAGES):
    """q_emb: (d,), chunk_embs: (n, d), both L2-normalised."""
    order = np.argsort(-(chunk_embs @ q_emb), kind="stable")   # same tie order as rrf_pages (D5)
    return rank_pages(order, chunks, k)


BM25_K1, BM25_B = 0.9, 0.4  # Pyserini defaults
_TOKEN = re.compile(r"\w+", re.UNICODE)


def tokenize(text):
    return _TOKEN.findall(text.lower())


class BM25:
    """Okapi BM25 over chunk texts (exploratory lexical baseline)."""

    def __init__(self, texts):
        docs = [Counter(tokenize(t)) for t in texts]
        self.tf = docs
        self.len = np.array([sum(d.values()) for d in docs], dtype=float)
        self.avg = self.len.mean() if len(docs) else 0.0
        df = Counter(w for d in docs for w in d)
        n = len(docs)
        self.idf = {w: np.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}

    def scores(self, query):
        s = np.zeros(len(self.tf))
        norm = BM25_K1 * (1 - BM25_B + BM25_B * self.len / max(self.avg, 1e-9))
        for w in set(tokenize(query)):
            if w not in self.idf:
                continue
            f = np.array([d.get(w, 0) for d in self.tf], dtype=float)
            s += self.idf[w] * f * (BM25_K1 + 1) / (f + norm)
        return s


def bm25_pages(index, query, chunks, k=K_PAGES):
    return rank_pages(np.argsort(-index.scores(query), kind="stable"), chunks, k)


RRF_M = 20   # top chunks taken from each query
RRF_C = 60   # RRF constant


def rrf_pages(q_embs, chunk_embs, chunks, k=K_PAGES):
    """Multi-query retrieval, page-level RRF (theory.md v0.3 "检索与合并"). q_embs: (m, d), row 0 = original.
    Per query: take its top RRF_M chunks, map to pages; a page's rank under that query = rank of its best chunk
    (pages covered by the same chunk share that rank; scores are exact fractions). Pages are fused by RRF over these per-query page ranks (constant RRF_C;
    ties: earlier in the original question's page ranking first). If fewer than k pages result, the list is
    filled from the original question's full ranking. A single query delegates to retrieve_pages."""
    q_embs = np.atleast_2d(q_embs)
    if len(q_embs) == 1:
        return retrieve_pages(q_embs[0], chunk_embs, chunks, k)
    sims = np.stack([chunk_embs @ q for q in q_embs], 1)  # (n, m); same mat-vec as retrieve_pages (D7)
    full0 = rank_pages(np.argsort(-sims[:, 0], kind="stable"), chunks, k=10 ** 9)  # original's page order
    pos0 = {p: i for i, p in enumerate(full0)}
    score = {}
    for j in range(sims.shape[1]):
        top = np.argsort(-sims[:, j], kind="stable")[:RRF_M]
        seen = set()
        for r, ci in enumerate(top):  # r = chunk rank; pages sharing their best chunk share its rank
            for p in chunks[ci]["pages"]:
                if p not in seen:
                    seen.add(p)
                    score[p] = score.get(p, 0) + Fraction(1, RRF_C + r + 1)  # exact, so ties stay ties
    fused = sorted(score, key=lambda p: (-score[p], pos0[p]))[:k]
    return fused + [p for p in full0 if p not in score][:k - len(fused)]


def max_pages(q_embs, chunk_embs, chunks, k=K_PAGES):
    """Multi-query retrieval by max fusion (D11, replaces page-level RRF after the failed positive control): a chunk's
    score is its highest cosine over all queries (row 0 = original), pages are ranked by their best chunk. A single
    query gives exactly retrieve_pages (P1 / P2 unchanged); ties keep chunk order (stable sort)."""
    q_embs = np.atleast_2d(q_embs)
    sims = np.stack([chunk_embs @ q for q in q_embs], 1).max(1)   # same mat-vec as retrieve_pages (D7)
    return rank_pages(np.argsort(-sims, kind="stable"), chunks, k)


FUSE = {"rrf": rrf_pages, "max": max_pages}
