# Candidate research questions and negation check, 2026-12-01

Stage 2 (§2 + §3 of the theory-first prompts). Built only on `literature-matrix.md` and the three slice files; IDs use the namespace defined there. "Not found" always means not found within the searches logged in the slice files (2026-12-01).

Constraint from the user (2026-12-01): option A. Keep the submitted proposal's system frame (fixed vs structure-aware chunks; single query vs LLM decomposition; MMLongBench-Doc text-oriented subset). Broad background fixed: long PDFs.

---

## K1. Does decomposition need structure? (chunking × decomposition interaction)

- **Source evidence:** no study crosses the two factors (R3: every `CH` study uses one query; every `DE` study fixes chunking). Sub-questions drop entities/constraints (`DE.D7` Recall@2 −18.29%). Section/title-path prefixes help retrieval (`CH.C8`, `CH.C15`). Decomposition hurts in some long-document setups (`DE.L2`).
- **Why it matters:** explains the R1 conflict (decomposition helps in some papers, hurts in others) with a document-side variable that previous work never varied.
- **Our explanation (mechanism, [I]):** a decomposed sub-question is short and loses context; a structure-aware chunk carries its section path and coherent context, which restores the lost constraint at matching time. So decomposition should help more with structure-aware chunks than with fixed chunks, mainly on cross-page questions.
- **Competing explanations:** (a) structure chunks are simply larger → more context per hit (budget confound); (b) any gain comes from keeping the original query / reranking, not from decomposition (`DE.D6`, `DE.L5`); (c) gains are noise (≈3 pp floor, `DE.L5`).
- **Data:** MMLongBench-Doc (public, page-level evidence, SIN/MUL/UNA labels).
- **Minimal test:** 2×2 factorial {fixed, structure} × {single query, anchored decomposition}, equal token budget, paired per question; page recall + Acc/F1 split by SIN/MUL/UNA. Only one cell (fixed + decomposition) is new relative to the proposal.

| Negation check | Content |
|---|---|
| Evidence for | Design cell empty in all three slices (R3); mechanism pieces each have source support (`DE.D7`, `CH.C8`, `CH.C15`) |
| Risk: already done | Agentic systems combine structure tools and multi-step retrieval (`CH.C1`, `CH.C5`, `CH.C13`), but never as a separable factorial. Partial overlap, not duplicate |
| Risk: "A+B never combined" | Not a gap by itself; survives only because the mechanism predicts an *interaction*, and a specific one: larger structure gain for sub-questions that lost a constraint |
| Risk: manipulation fails | Many MMLongBench-Doc PDFs are slides/brochures; if PyMuPDF finds no heading hierarchy, structure chunks ≈ fixed chunks |
| Risk: power | Interaction effects need more data than main effects; text-oriented cross-page n is unknown |
| Still to verify | Subset size; heading-detection rate; whether `DE.L2`'s negative result used replacing (not anchored) decomposition (slice says yes, per its description) |
| **Cheapest kill experiment** | Parse the subset's PDFs with the planned parser and count (i) documents with a usable heading hierarchy and (ii) text-oriented MUL questions on them. **Drop K1 if** usable-heading documents cover < ~100 MUL questions, or structure chunks differ from fixed chunks in < ~30% of boundaries |

**Verdict: survives (conditional on the kill experiment).**

## K2. Anchored vs replacing decomposition

- **Source evidence:** R1 pattern (helping setups keep the original query + rerank: `DE.D6`, `DE.L4`; hurting setups replace it: `DE.D5`, `DE.D8`, `DE.L2`).
- **Negation:** `DE.D6` (ACL SRW 2025) already uses and motivates anchoring; testing it on long PDFs is a domain transfer — "换数据集" does not count as novelty under §4. Also already the obvious engineering choice.
- **Verdict: killed as a research question.** Keep as a *fixed design decision* in K1 (anchored decomposition), optionally one ablation row.

## K3. Retrieval depth and the unanswerable trade-off

- **Source evidence:** R5. Single-round RAG raises UNA accuracy (`BM.R3` 69.3 → 77.2); iterative retrieval lowers it (`DE.L3` 70.4 → 45.7). Not analysed in any paper read.
- **Mechanism [I]:** more retrieved, partially related evidence shifts the reader from refusing to answering.
- **Negation:** confounded with model refusal style (`BM` §3.3); small n; unanswerable questions have no evidence source, so "text-only subset" is undefined for them — must include all UNA questions on selected documents. Novelty modest alone.
- **Verdict: survives only as a secondary, exploratory prediction.** Costs nothing extra: measurable from K1's runs (UNA accuracy vs number of retrieved pages per condition).

## K4. Page recall vs answer quality divergence

- **Source evidence:** R6 (`CH.C3`; `BM.S1` App. D).
- **Negation:** a real test needs paragraph-level gold evidence, which MMLongBench-Doc lacks → manual annotation, which the proposal already lists as a key risk. Mostly a metric-validity note.
- **Verdict: killed as a research question.** Keep as a measurement rule: report page recall *and* answer metrics, and flag cases where they disagree.

## Excluded before checking
- Parser / OCR effects (`BM.B2`, `BM.B6`, `CH.C7`): large, but outside the proposal's scope. Handled by fixing one parser for all conditions.

---

## Result of stage 2 (first pass, superseded)

First pass kept K1. **Superseded on 2026-12-01 after independent review** — see below.

---

## Update 2026-12-01: K1 killed

Sources: `adviser-review-gemini-neon-2026-12-01.md` (Gemini 4 Neon, verdict 放弃) + new nearest neighbour.

1. **Mechanism inverted** (reviewer, verified): `DE.D7`'s loss is a *query-side* bridge entity that is only known after answering sub-question 1; a section prefix on the chunk cannot restore it. `CH.C15` (private data, retracted figures) and `CH.C8` (layout detection + LoRA) do not support rule-based PyMuPDF chunking.
2. **Design cell not empty.** New neighbour **N1 = arXiv 2607.24781**, Chong 2026, "Three Sides of Retrieval: Factorial Evidence for Document-Side, Query-Side, and Answer-Side Complementarity in RAG" (full text read via pdftotext). Factorial ToC-page retrieval × decomposition (AS) × completeness check (CC); 8 enterprise documents; 1,280 conditions. [F] ToC main effect d=+0.41 (p=0.031), ToC×CC no interaction (p=0.317, §1, §7.1); adding AS to ToC+CC d=−0.14, p=0.262 (§7.4). [F] Limitations §8: 40 unique queries, LLM-as-judge with system-generated references, queries designed to favour ToC. [F] §3.3 argues — without measuring — that decomposition cannot find evidence "semantically distant from all reasonable sub-queries"; §7.2 says multi-section queries benefit most but uses designed query types, not a measured distance.
3. **Power** (reviewer): an interaction on the text-oriented MUL subset is likely below the ≈3 pp noise floor (`DE.L5`).

## K5. Evidence dispersion as the moderator: when does each component help?

- **Source evidence:** proposal's own motivation ("evidence distributed across distant sections"). N1 §3.3/§7.2 and HQDR (Findings ACL 2026, 2026.findings-acl.209, abstract only) motivate with scattered evidence but do not measure dispersion. MMLongBench-Doc provides gold evidence pages per question, so dispersion is computable (`BM.B1`). Not found within: 3 WebSearch queries on 2026-12-01 ("question decomposition retrieval gain evidence distance dispersion long document QA distant sections"; "multi-query retrieval benefit depends on semantic distance between evidence passages…"; "MMLongBench-Doc evidence page distance cross-page analysis…") plus the three slices: any study measuring decomposition or structure gains as a function of evidence-page distance.
- **Mechanism [I]:** a single query embedding sits near one region of the document. When evidence pages are far apart in content (different sections/topics), one query cannot be close to all of them, so the far piece is missed; sub-queries target each piece separately. When evidence is co-located (same section, adjacent pages), a single structure-aware chunk/section already covers it, and extra sub-queries only add distractors.
- **Distinctive prediction (crossover):** decomposition gain in all-evidence recall *increases* with evidence dispersion; structure-aware chunking gain is largest at *low* dispersion (co-located evidence). Neither N1 nor any slice paper reports this crossover.
- **Operationalisation:** dispersion = (a) page distance between evidence pages, (b) number of distinct detected sections spanned, (c) embedding distance between evidence pages. Mechanism predicts (c) explains gains better than (a).
- **Competing explanations & controls:**
  - number of evidence pages ↔ dispersion → compare near vs far *at fixed count = 2*;
  - question form (explicit comparisons of two named entities are both far and easy to decompose) → tag question form, include as covariate;
  - budget: more queries = more retrieved pages → equal page/token budget across pipelines;
  - anchoring/reranking (`DE.D6`) → anchored decomposition in all decomposition conditions.
- **Fit with proposal:** pipelines (1)–(3) unchanged; no 4th pipeline needed (optional). Directly implements the proposal's "determine when the added complexity is useful".
- **Power:** dispersion is a per-question continuous moderator over all answerable multi-evidence questions (paired differences per question), not a 2×2 interaction on a filtered subset.

| Negation check | Content |
|---|---|
| Risk: already done | Not found within the searches above; N1 measures query *types*, not distance, with 40 designed queries and an LLM judge |
| Risk: no variance | If most MUL questions have adjacent evidence pages, there is nothing to moderate |
| Risk: decomposition ≈0 or negative overall | Still informative: the moderator analysis locates where it hurts least / helps; but a flat null across dispersion would kill the mechanism |
| Risk: novelty is "only an analysis" | Acceptable for the course; for publication, the crossover prediction is the claim |
| **Cheapest kill experiment** | From MMLongBench-Doc metadata only (no model runs): count answerable questions with ≥2 evidence pages whose sources are text-extractable, and plot evidence-page distance. **Drop K5 if** < ~100 such questions, or < ~25% of them have evidence ≥ 5 pages apart (insufficient spread) |

**Verdict: survives (pending kill experiment and user confirmation). Runner-up:** the reviewer's rewrite of K1 ("chunk integrity vs multi-query budget truncation").

### K5 kill experiment — result (2026-12-01)

Script: `group_project/scripts/k5_kill_check.py`; data: `group_project/data/mmlongbench_meta/samples.json` (GitHub `mayubo2333/MMLongBench-Doc`, `data/samples.json`; 1,082 questions, 228 with no evidence pages vs 223 in the paper — discrepancy to note). Span = last − first evidence page.

| Subset (answerable, ≥2 evidence pages) | n | docs | span ≥ 5 | exactly-2-page questions: near (≤2) / far (≥5) |
|---|---|---|---|---|
| Strict: Pure-text + Layout only | 73 | 49 | 26 (36%) | 34 / 1 |
| Lenient: + Table | 161 | 80 | 51 (32%) | 81 / 21 |

- Strict subset **fails** the n ≥ ~100 threshold, and the fixed-count (2-page) near/far control is impossible (1 far question).
- Lenient subset **passes** both thresholds (161 ≥ 100; 32% ≥ 25%). Fixed-count control feasible but the far group is small (21) → only large effects detectable there.
- Power options: (a) use single-page text questions as the dispersion = 0 anchor in a per-question regression; (b) add a second benchmark with gold evidence pages (e.g. LongDocURL, `BM.B2`) — license and text-extractability unverified.
- Scope note: including Table-sourced questions uses PyMuPDF text of tables, not "sophisticated table understanding" (still out of scope per proposal).

**K5 status: survives on the lenient subset; needs user decision on including table-sourced questions.**
