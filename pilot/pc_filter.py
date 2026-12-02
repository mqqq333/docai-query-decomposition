"""Positive-control question filter (theory.md "阳性对照": one natural question, no explicit coordination; D3, D5, D6).
Shared by pc_llm.py (generation) and pc_retrieval.py (re-checked before the pass test)."""
import re

WH = r"(?:what|who|whom|whose|when|where|which|why|how)"
EXPLICIT = re.compile(
    r"\b(and also|as well as|respectively|both|first(ly)?|second(ly)?)\b"
    r"|\b(?:and|or|but|while|plus)\s+" + WH + r"\b"                          # "... and who is ..."
    r"|,\s*(?:and|or|but|while|plus)\s+(?:[\w-]+\s+){1,2}" + WH + r"\b"     # "..., and in which ..." (D8)
    r"|;|\(\s*(?:[1-9a-b]|i{1,3}|iv)\s*\)|\b(?:[1-9a-b]|i{1,3}|iv)[).:](?!\d)|\b[1-9a-b]\s*[-\u2013\u2014]\s"
    r"|[\u2022\u00b7\u25aa\u25cf\u25e6]|(?:^|[,:]\s*)[-*]\s",
    re.IGNORECASE)


def passes(q):
    q = q.strip().strip('"')
    return bool(q) and q.count("?") == 1 and q.endswith("?") and not EXPLICIT.search(q) and len(q.split()) <= 60
