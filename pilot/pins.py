"""Pinned embedding-model snapshots (experiments/plan.md; cluster cache refs/main = these, 2026-12-02)."""
from sentence_transformers import SentenceTransformer

REV = {"BAAI/bge-m3": "5617a9f61b028005a4858fdac845db406aefb181",
       "intfloat/e5-large-v2": "f169b11e22de13617baa190a028a32f3493550b6",
       "thenlper/gte-large": "4bef63f39fcc5e2d6b0aae83089f307af4970164"}


def load_st(name, device="cuda"):
    return SentenceTransformer(name, revision=REV[name], device=device)
