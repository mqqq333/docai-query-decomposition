# Independent rebuttal of theory.md v0.1 — Gemini 4 Neon (high), via agy (fresh session), 2026-12-01

Verdict: **不通过**. Strongest reason: one undefined MDE reused across 5 statistics on different scales; H2 as an under-powered three-way equivalence test creates a non-falsifiable grey zone; N1 §3.3 mis-framed as the opposite of H1 (straw man).

v0 objections: 1,2,3,5,6,7,8,11 resolved; 4,9,10,12,13 partly resolved.

New problems: (1) MDE/SESOI mismatch, test count inconsistent; (2) RRF without reranker under a token budget spreads hits over more distinct pages → inflates page hit; RRF parameters undefined; DE.D6 cited for "no reranker" although D6's reranker mattered and supporting-fact EM fell 18.4→17.0 with qd; (3) H3 conditioning on P2-missed pages + lower correlation of sub-queries vs paraphrases → selection/resampling artefact; max pairwise distance grows mechanically with number of evidence pages; table garble may dominate page embeddings; (4) scope too large for the course — trim P4/H2, focus H1/H1b/H3.

Chain: structure demoted → novelty is decomposition-only; §2 conflicts are end-to-end QA in multimodal systems while §5 is text page-hit. Citation spot-checks: CH.C1 mostly accurate (variant is "neural-only dynamic agent"); DE.L4 accurate but cross-modal (visual page retrieval + GRPO verifier); N1 §7.4/Exp1 accurate, §3.3 mis-framed; line 91 misapplies N1's ToC×CC no-interaction to chunking×decomposition.

## Main session's verification
- Text-only subset = **72** (script rerun after dedup fix), not 73 → confirmed.
- N1 §3.3 (ts.txt line 33): "If the relevant chunks are semantically distant from all reasonable sub-queries, decomposition cannot find them" → about evidence–sub-query distance, not inter-evidence distance → confirmed.
- N1 no-interaction result is ToC×CC (§7.1) → confirmed misapplied.
- All other points accepted as design criticism. Implemented in v0.2.
