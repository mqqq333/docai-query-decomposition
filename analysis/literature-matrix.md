# Literature matrix (merged index), 2026-12-01

Stage 2 of the theory-first workflow. The full per-paper tables (research question, assumption, data, method, protocol, compute, findings, failure conditions, author-stated limits, source locations, our analysis) live in the three slice files. This file merges them, removes duplicates and records cross-slice relations. It adds no new source facts.

| Slice file | Scope | Papers verified (full text) |
|---|---|---|
| `lit-slice-benchmarks.md` | Long-document QA benchmarks, survey, RAG results on them | 14 |
| `lit-slice-chunking.md` | Structure-aware / hierarchical / semantic chunking | 15 |
| `lit-slice-decomposition.md` | Question decomposition, multi-query, iterative retrieval | 16 (some abstract-only rows are marked there) |

## ID namespace

IDs repeat across slices (e.g. `L2` means different papers), so this file prefixes the slice: `BM.` benchmarks, `CH.` chunking, `DE.` decomposition.

Duplicates across slices:
- MDocAgent = `BM.R1` = `DE.L1`
- Doc-V* = `BM.R2` = `DE.L3`
- DocLens = `CH.C13` (decomposition slice logged it abstract-only)
- DocHop = `BM.B7` (used as context in `DE` §3.2)
- MMLongBench-Doc = `BM.B1`

## Search coverage and gaps (from the three search logs)

- Searched 2026-12-01 via WebSearch and the arXiv API; Firecrawl ran out of credits, DBLP blocked automated access, Semantic Scholar rate-limited.
- Consequence: venues for many 2025–2026 arXiv papers are unverified (marked in slice files). ACL Anthology was not systematically queried.
- Found but not read: Loong, VLD-RAG, MMRAG-DocQA (benchmarks slice); Least-to-Most, Query Rewriting (Ma et al.) (decomposition slice); GRITHopper, AWM (abstract only).
- Every "not found" statement below means: not found within these sources, 2026-12-01, with the keywords in the slice search logs.

## Cross-slice relations (inference [I] unless marked [F]; evidence IDs given)

### R1. Decomposition helps only in some setups; the conflict is unexplained
- Helps: `DE.D6` (Hits@10 +2.9), `DE.D9` (−1.4 EM without it, p=0.004), `DE.L4` (−2.4 on MMLongBench-Doc without it).
- Hurts or no effect: `DE.L2` SimpleDoc's transplant of Plan*RAG on MMLongBench-Doc (MUL 25.35 vs single-query 30.61), `DE.D5`, `DE.D7`, `DE.D8`.
- [I] Pattern: helping setups keep the original query and rerank against it; hurting setups replace it. No paper manipulates this variable directly.

### R2. Structure-aware chunking helps only in some conditions
- No/neutral gain: `CH.C2`, `CH.C4`, `CH.C7`, `CH.C11`; ≈0 on plain-text questions (`CH.C5`, `CH.C13`).
- Gain: `CH.C3`, `CH.C8`, `CH.C14`; gains concentrate on multi-page questions in `CH.C1` (0.450 vs 0.372).
- [I] Part of the conflict is terminology ("structure" = headings/elements vs embedding-similarity boundaries) and unequal retrieval budgets.

### R3. Nobody crosses chunking × decomposition
- [F] Every chunking study in `CH` uses single-query retrieval (`CH` §3.2); every decomposition study in `DE` takes chunking as fixed.
- Multi-step retrieval with structure appears only inside agentic systems (`CH.C1`, `CH.C5`, `CH.C13`), confounded with other tools.
- Not found within the searches above: a factorial chunking × decomposition study on long-document QA.

### R4. Sub-question failure modes interact with chunk content
- [F] `DE.D7`: dependent sub-questions lose the entity ("this author"), Recall@2 −18.29% on average.
- [F] `CH.C8`, `CH.C15`: heading / title-chain prefixes on chunks improve retrieval.
- [I] Hypothesis linking them: a structure-aware chunk carrying its section path supplies the context a short sub-question has lost, so structure should matter *more* when queries are decomposed. Untested in any paper read.

### R5. Retrieval moves the unanswerable trade-off in opposite directions
- [F] Single-round text RAG raises UNA accuracy vs full text (`BM.R3`: 69.3 → 77.2) while lowering SIN/MUL.
- [F] Iterative retrieval lowers UNA accuracy (`DE.L3`/`BM.R2`: 70.4 → 45.7) while raising MUL.
- [I] More retrieved evidence may push the model from refusing to answering. Not analysed in any paper read.

### R6. Page recall and answer quality can diverge
- [F] `CH.C3`: element chunks have lower gold-page accuracy (67.4 vs 73.1) but higher QA (53.2 vs 36.9).
- [F] `BM.S1` App. D: page-atomic Recall@K is "not precise enough".
- [I] Page recall alone may rank pipeline 1 above pipeline 2.

### R7. Evaluation blind spots shared by all three slices
- [F] No defined text-only subset of MMLongBench-Doc (`BM` §4.3.1).
- Not found: text-retriever recall split by single- vs cross-page (`BM` §4.3.2); chunking ablation split by SIN/MUL (`CH` §3.4); decomposition on/off split by SIN/MUL/UNA (`DE` §3.5).
- [F] Noise floor ≈3 pp on MMLongBench-Doc (`DE.L5`); many reported gains are smaller (`DE.L4` 2.4).
- [F] Judges differ across papers (`BM` §4.3.5); numbers are not comparable across papers.

### Most decision-relevant numbers (all [F]; locations in slice files)
- Text RAG vs full text, MMLongBench-Doc (`BM.R3` Tab. 1): full Acc 36.9 (SIN 32.8 / MUL 21.9 / UNA 69.3); RAG-BGE-m3 36.0 (29.2 / 19.4 / 77.2).
- Text retriever page recall @5 pages (`BM.R4` Tab. 3): BM25 42.0, BGE-M3 51.3.
- Text-only reader given gold evidence (`BM.R4` Tab. 1, Qwen3-8B): SIN 42.7 / MUL 35.7 / UNA 89.2.
- Decomposition transplant (`DE.L2`): Plan*RAG MUL 25.35 vs single-query 30.61.
