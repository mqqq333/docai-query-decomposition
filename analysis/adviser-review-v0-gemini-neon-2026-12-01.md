# Independent rebuttal of theory.md v0 — Gemini 4 Neon (high), via agy (fresh session), 2026-12-01

Verdict: **不通过** (fail). Full reply archived from the session; key points and the main session's verification below.

| # | Reviewer objection | Verified by main session | Status |
|---|---|---|---|
| 1 | Reranking merged pool against the original query with the same embedding makes P3 ≡ P2 (gain = 0); a cross-encoder would confound reranking with decomposition | Logic checked: merged pool ⊇ P2's top-B, so same-vector rerank returns P2's top-B | **Accepted** |
| 2 | H3 defined as (P3−P2) vs (P2−P1) shares P2 with opposite signs → artefactual crossover if P2 degrades / ceiling effects | Not automatic (requires P2 to degrade differently from P1/P3), but ceiling/nonlinearity can produce it | **Accepted (partly)** |
| 3 | Mechanism is semantic distance but primary X is page span | Correct | **Accepted** |
| 4 | N1 §3.3 predicts decomposition fails for semantically distant evidence = opposite to H1; v0 used it as gap support | N1 §3.3 is about evidence–sub-query distance; it is a competing prediction, not support | **Accepted** |
| 5 | H2 (largest structure gain at low dispersion incl. X=0) conflicts with CH.C2/CH.C13 cited in §2 | Partly: C2/C13 concern evidence-sparse / plain-text questions | **Accepted: drop X=0 anchor** |
| 6 | CH.C1 gain is layout graph + dynamic agent, not structure chunking (§4.2 neural-only variant already beats baselines) | Slice row confirms | **Accepted: reword** |
| 7 | DE.L4 −2.4 is hierarchical decomposition with RL-trained verifier, not "keep original + rerank" | Slice row: decomposition + verification; reword | **Accepted** |
| 8 | CH.C3 numbers mix baselines (page 73.1 = Base256; QA 48.2 = Base512; Base256 QA 36.9) | Slice row confirms | **Accepted: fix E2** |
| 9 | N1 Exp1 = SE×ToC×CC (no AS); ToC×AS×CC only in Exp2; ToC is parallel page retrieval, not chunking | Plausible from N1 text; reword as "structure-side retrieval" | **Accepted** |
| 10 | 88/161 questions involve Table; far 2-page group 20/21 Table; script counts before dedup | Re-ran: n = 160 after dedup (2 questions had duplicate pages); 88 with Table; far 2-page 20/21 with Table (12 table-only); doc types differ (far: research/financial reports; near: guidebooks/brochures). Script fixed | **Accepted** |
| 11 | n=21 far group detects only ~25–30 pp effects | Consistent with small n; to be quantified by power simulation | **Accepted** |
| 12 | Explicit composite-question positive control leaks the decomposition boundary and becomes an escape hatch | Accepted | **Accepted** |
| 13 | MDE missing; primary metric ambiguous (proportion vs all-hit); asymmetric criteria; H3 no statistical definition | Correct | **Accepted** |

Required changes (reviewer §7) → implemented in theory.md v0.1:
1. Decouple reranking/shared P2: define merge without reranker (RRF), add multi-query control P2m and fixed+decomposition P4 (full 2×2), test interaction in one model.
2. Re-define X (semantic distance primary, computed with a different embedding model), drop X=0 anchor, covariates for length / evidence count / Table / doc type; equal-pages control; H3 on P2-missed pages.
3. Lock falsification: single primary metric, symmetric tests, MDE from power simulation before v1; n=21 far group exploratory only; implicit composite control with pre-registered pass rule and no re-tuning on main data.
