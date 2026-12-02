# Independent rebuttal of theory.md v0.2 — Gemini 4 Neon (high), via agy (fresh session), 2026-12-01

Verdict: **修改后通过** (pass after minor changes). Bar used: refutable, coherent, honest, feasible for a course project.

Required minor changes (reviewer):
1. H3: compute Δsim with an external embedding model; test (a) Δsim_ext predicts recovery and (b) P3 sub-queries have higher Δsim than P2m paraphrases on P2-missed pages; drop the slope-difference criterion (it could falsely reject a true mechanism because RRF treats equal retrieval-Δsim alike).
2. Drop the DE.L5 3 pp noise floor as justification for SESOI = 5 pp (it is the full-set paired-CI noise, not applicable to ~53 questions per tercile); declare 5 pp as a practical threshold from decomposition's extra cost.
3. State marginal standardization explicitly for the tercile contrast under logistic regression + cluster bootstrap; keep H3 on the pp scale.
4. Fix N1 §7.2 (about ToC, not decomposition) and E1's BM.R3 citation (R3: single-round RAG raises UNA 69.3→77.2, opposite direction); explain the shift of emphasis relative to the proposal title.

Review-2 objections: H2/scope, N1 §3.3 straw man, RRF artefact/parameters/DE.D6, citation details and counts → resolved. MDE/SESOI consistency, H3 artefact, §2/§5 chain and structure demotion → partly resolved (addressed by the changes above).
Spot-checked accurate: BM.R4, DE.D6, CH.C3, DE.L2.
Reverse results reportable; main risk is "inconclusive" from low power → Stage 4 power simulation and its pre-committed fallback are critical.

## Main session's verification and action
- N1 §7.2 (ts.txt line 1013) is "When ToC Helps and When It Does Not" → confirmed.
- DE.L5 row: "differences under about 3 pp on MMLongBench-Doc are treated as noise (§3, Limitations)" on the full set → confirmed not applicable as SESOI basis.
- All four changes implemented in theory.md v0.3 (see change log there). No fourth review run; the user decides the gate.
