# Models and benchmarks in long-PDF QA / RAG papers (compiled 2026-12-01)

Purpose: support the choice of BAAI/bge-m3 (dense retriever) + Qwen/Qwen3.5-9B (decomposition and reader) for text-only RAG on MMLongBench-Doc (MMLB), evaluated by evidence-page hit at K=5 pages.
Sources: (a) the 43 unique papers in `lit-slice-benchmarks.md` (BM.), `lit-slice-chunking.md` (CH.), `lit-slice-decomposition.md` (DE.); cells copy only what those notes state, "n/n" = not in notes. (b) 7 web searches + arXiv fetches on 2026-12-01 (rows N1–N9); for N-rows the depth of reading is stated per row. Nothing was re-downloaded for the 43 noted papers.
Abbrev.: LDU = LongDocURL; "text" = retriever and reader see text only; "MM" = images enter retrieval or reading.

## 1. Papers × models

### 1a. Papers evaluated on MMLB or LDU (most relevant)
| ID | Paper (arXiv, venue as noted) | Benchmarks | Text retriever(s) | Other retriever | Reader / generator | Modality | Page-retrieval metric reported | Location |
|---|---|---|---|---|---|---|---|---|
| BM.B1 | MMLongBench-Doc 2407.01523, NeurIPS'24 D&B | MMLB | none (Tesseract OCR, truncated, no RAG) | – | 10 LLMs on OCR text (e.g. GPT-4o, Mixtral-8x22B, Gemini-1.5-Pro); 14 LVLMs | text + MM | none (oracle-page experiment) | §4.1–4.4, Tab. 3 |
| BM.B2 | LongDocURL 2412.18424, ACL'25 | LDU | none (cut-off / merge input) | – | 26 configs, e.g. GPT-4o, O1-preview, Qwen2-VL; text via PyMuPDF or Docmind | text + MM | none | §4.3–4.4, Tab. 3–4 |
| BM.R1 = DE.L1 | MDocAgent 2503.13964 | MMLB, LDU, PaperTab, PaperText, FetaTab | ColBERTv2 (top-1/4) | ColPali | Llama-3.1-8B (text arm), Qwen2-VL-7B | MM (text arm reported) | none (GPT-4o binary acc) | §4.1, Tab. 1, 3 |
| BM.R2 = DE.L3 | Doc-V* 2604.13731, ACL | MMLB, LDU, DUDE, MP-DocVQA, SlideVQA | BGE-Large, BM25 | ColQwen | Qwen2.5-VL-7B (reads page images) | MM | Page-F1: BGE-Large 17.6 (9 pp), BM25 20.5 (10 pp), ColQwen 30.9 | Tab. 2 |
| BM.R3 | MLDocRAG 2602.10271 (preprint) | MMLB, LDU | BM25, BGE-m3 (top-5 chunks ≤1,200 tok, MinerU) | graph / MM RAG | Qwen2.5-VL-32B; judge Qwen2.5-72B | text rows + MM | none | §4.1–4.3, Tab. 1 |
| BM.R4 | MM-Doc-R1 2604.13579 | MMLB (trained on LDU) | BM25, BGE-M3 (Doc2X Markdown, page chunks, top-4) | ColQwen | Qwen3-8B (text RAG + gold-evidence bound) | text rows + MM agent | page recall @5 pp: BM25 42.0, BGE-M3 51.3, ColQwen 65.4 | Tab. 1, Tab. 3 |
| CH.C1 | LAD-RAG 2510.07233 | MMLB, LDU, DUDE, MP-DocVQA | E5, BGE, BM25 (baselines) | ColPali, RAPTOR, GPT-4o graph | Phi-3.5-V, Pixtral-12B, InternVL2-8B, GPT-4o | MM | Perfect Recall, irrelevant-page ratio | §3.2–3.3, Tab. 1–2 |
| CH.C13 | DocLens 2511.11552 | MMLB, FinRAGBench-V | none (LLM page navigator over screenshots + OCR) | – | Gemini-2.5-Pro/Flash, Claude-4-Sonnet | MM | page recall 97.3 | §5.2, Tab. 1 |
| DE.L2 | SimpleDoc 2506.14035 | MMLB, LDU, PaperTab, FetaTab | none | ColQwen-2.5 + VLM page summaries | Qwen2.5-VL-32B, Qwen3-30B-A3B (+7B/8B) | MM | all-hit, page F1 | Tab. 1–3 |
| DE.L4 | HiEvi-RAG 2607.04625 | PaperTab, FetaTab, MMLB, LDU | none | ops-ColQwen3-4B | Qwen3.5-4B (decomposer), Qwen3-VL-8B (verifier) | MM | Recall/NDCG/MRR@K | §3–4, Tab. 3–5 |
| DE.L5 | Empirical study of VLM pipelines 2609.29933, EMNLP'26 Industry | MMLB, LDU | BM25, BGE-M3 (+ Nem-CE, Cohere rerank, SIRA, Scout LLM rerank) | ColQwen2.5 | **Qwen3.5 4B/9B/27B (local)**, Claude Sonnet 4.5 | plain text, MinerU text, images | Hit@5 (answerable subset) | §3, Tab. 2, §4.3 |
| BM.S1 | MM-RAG survey 2510.15253, ACL'26 | compiled | compiled (secondary) | – | – | – | R@K/MRR/nDCG compiled | App. A Tab. 4 |

### 1b. Other noted papers (not on MMLB/LDU; used for retriever/reader conventions)
| ID | Paper (arXiv, venue as noted) | Benchmarks | Retriever(s) | Reader(s) | Mod. | Retrieval metric | Location |
|---|---|---|---|---|---|---|---|
| BM.B3 | FinanceBench 2311.11944 | FinanceBench | OpenAI ada-002 (LangChain + Chroma) | GPT-4-Turbo, Claude2, Llama2 | text | none | §4, Tab. 2 |
| BM.B4 | DocBench 2407.10701 | DocBench | none (fitz full text) | 15 LLMs incl. GPT-4, Llama-3 8B | text | none | Tab. 4 |
| BM.B5 | M-LongDoc 2411.06176 | M-LongDoc | BM25, BGE-M3 (MRR only); ColPali used | Qwen2-VL-7B, Gemini-1.5-Pro | MM | MRR: BM25 43.1, BGE-M3 52.1, ColPali 67.4 | App. A.2 Tab. 5 |
| BM.B6 | OHRBench 2412.02592, ICCV'25 | OHRBench | BM25, BGE-M3 (top-2) | Qwen2-7B/72B, Llama-3.1-8B | text | LCS evidence inclusion | §4.1 |
| BM.B7 | DocHop 2609.02059, ICML'26 | DocHop (single page) | none | MLLMs (e.g. GPT-5.2) | MM | none | §4 |
| BM.L1 | Retrieval meets long context 2310.03025, ICLR'24 | 7 text QA sets | Dragon, Contriever, OpenAI emb. | Llama2-70B, GPT-43B | text | – | §3.2 |
| BM.L2 | LC LLMs meet RAG 2410.05983 | NQ + others | e5, BM25, Contriever | n/n (Gemini-1.5-Pro named) | text | recall@k | §3.1–3.3 |
| CH.C2 | HiChunk 2509.11552 | HiCBench, LongBench, Qasper, GutenQA, OHRBench | **bge-m3** | Llama3.1-8B, Qwen3-8B, Qwen3-32B | text | evidence recall | §5.1 |
| CH.C3 | Financial report chunking 2402.05131 | FinanceBench | multi-qa-mpnet | GPT-4 | text | gold page in top-10 | Tab. 4 |
| CH.C4 | Is semantic chunking worth it 2410.13070 | BEIR-stitched, RAGBench | stella_en_1.5B_v5 | gpt-4o-mini | text | F1@5 | §4 |
| CH.C5 | PDFTriage 2309.08872 | own 82 PDFs | ada-002 (baselines) | gpt-35-turbo | text | none | §5.2 |
| CH.C6 | Rethinking chunk size 2505.21700 | NarrativeQA, NQ, … | Stella-1.5B, Snowflake-arctic-l-v2 | none | text | R@1–5 | §3–4 |
| CH.C7 | PDF parsing + chunking 2604.12047, ICSE-SEIP'26 | FinanceBench, TableQuest | SPLADE and others (full list n/n) | GPT-4o-mini (judge) | text (6 parsers incl. PyMuPDF) | page P@1, R@3, MRR | Tab. 10 |
| CH.C8 | MultiDocFusion 2604.12352, EMNLP'25 | DUDE, MPVQA, CUAD, MOAMOB | n/n | n/n (3–8B LLMs build header tree) | text (OCR) | P/R/nDCG | §4–5 |
| CH.C9 | DISRetrieval 2506.06313, ACL'26 | QASPER, QuALITY, NarrativeQA | OpenAI embedding | GPT-4.1-mini | text | token-level F1 | Tab. 1 |
| CH.C10 | RAPTOR 2401.18059 | NarrativeQA, QASPER, QuALITY | SBERT | GPT-3, GPT-4, UnifiedQA | text | none | §4 |
| CH.C11 | Late chunking 2409.04701 | BEIR, LongEmbed | long-context embedders (names n/n) | none | text | nDCG@10 | Tab. 2 |
| CH.C12 | Dense X 2312.06648, EMNLP'24 | NQ, TQA, WebQ, SQuAD, EQ | SimCSE, Contriever, DPR, GTR | FiD, LLaMA-2-7B | text | passage R@5 | §5–6 |
| CH.C14 | 36 chunking strategies 2603.06976 | UltraDomain | **bge-m3**, MiniLM, POTION ×3 | Mixtral-8x22B (judge only) | text | nDCG@5, Hit@5 | Methods |
| CH.C15 | Title-chain prefixes 2608.00824 | private KB | text-embedding-v4 | LLM rerank, DeepSeek annotators | text | MRR@5 | §3 |
| DE.D1 | Self-Ask 2210.03350, Findings EMNLP'23 | 2Wiki, MuSiQue, Bamboogle | web search API | GPT-3 davinci-002 | text | – | §3 |
| DE.D2 | IRCoT 2212.10509, ACL'23 | HotpotQA, 2Wiki, MuSiQue, IIRC | BM25 | code-davinci-002, Flan-T5 | text | paragraph recall | §4–5 |
| DE.D3 | HyDE 2212.10496 | DL19/20, BEIR, Mr.TyDi | Contriever | InstructGPT | text | nDCG@10 | Tab. 2 |
| DE.D4 | RAG-Fusion 2402.03367 | Infineon docs | vector search (n/n) | n/n | text | none | §Method |
| DE.D5 | Plan*RAG 2410.20753 | HotpotQA, StrategyQA, MuSiQue, PopQA | Contriever-MS MARCO | GPT-3.5, Llama2-13B, Llama3.1-8B | text | P/R (Tab. 4) | §5 |
| DE.D6 | QD for RAG 2507.00355, ACL SRW'25 | MultiHop-RAG, HotpotQA | bge-large-en-v1.5 + bge-reranker-large | Qwen2.5-32B-Instruct | text | Hits@k, MRR | §4, Tab. 1 |
| DE.D7 | ChainRAG 2502.14245, ACL'25 | LongBench (MuSiQue/2Wiki/HotpotQA) | text-embedding-3-small + BGE reranker | GPT-4o-mini, Qwen2.5-72B, GLM-4-Plus | text | Recall@2 | §4 |
| DE.D8 | Agent-orchestrated RAG 2606.05658 | DevOps KB, MuSiQue | BGE (version n/n) | Llama-3.1-8B-Instruct | text | source recall, MRR | §III, Tab. III |
| DE.D9 | Dissecting agentic RAG 2606.21553 | HotpotQA | dense (n/n), BM25, hybrid + cross-encoder | Qwen2.5-7B-Instruct | text | – | §3 |
| DE.D10 | Verification w/o sufficiency 2608.00585 | HotpotQA, 2Wiki, MuSiQue, SQuAD | NLI / embedding scorers | Qwen2.5 0.5–7B | text | pair AUC | §XII |
| DE.L6 | Page-aware RAG, EvalLLM 2609.34776 | EvalLLM 2026 (French PDFs) | BM25, multilingual-e5-large, bge-reranker-v2-m3 | gpt-5.4-mini | text (PyMuPDF) | page MRR@10, R@10 | §2, Tab. 2 |

### 1c. Step-2 search (2025–2026, text retrieval on MMLB/LDU)
| ID | Paper (arXiv, venue) | Benchmarks | Text retriever(s) | Reader | Mod. | Page metric | Location / how read |
|---|---|---|---|---|---|---|---|
| N1 | MMDocIR 2501.08828, EMNLP'25 Main | MMDocIR (built from MMLB + DocBench, §3.1) | DPR, ColBERT, BGE, E5, Contriever, GTE on OCR text vs VLM text | none (retrieval only) | text vs visual (DSE, ColPali, Col-Phi3) | page Recall@1: best text ColBERT 40.3 (OCR) / 45.8 (VLM text); Col-Phi3 57.0 | Tab. 5, 7, 11; HTML read partially (first 100k chars). Model versions of BGE/E5/GTE not checked. |
| N2 | DocsRay / pseudo-TOC RAG 2507.23217 (preprint) | MMLB | **BGE-M3 + multilingual-E5-large** (concatenated) | Gemma-3 4B / 12B / 27B (also converts figures/tables to text) | text-centric after MM conversion | none; acc 31.8 / 62.8 / 64.7 | Tab. 2; HTML read (first 100k chars) |
| N3 | MHier-RAG 2508.00579 (preprint) | MMLB, LDU | baseline ColBERTv2 + LLaMA-3.1-8B; own: text-embedding-v4, multi-qa-mpnet | Qwen-turbo, GPT-4o, DeepSeek-chat, ERNIE-turbo (API) | MM | none | Tab. 1 (MMLB baseline; Acc 23.7 per fetch, column alignment uncertain), Tab. 2 (LDU 49.1); HTML via fetch tool |
| N4 | M3DocRAG 2411.04952 | MMLB and others | text baseline ColBERTv2 + Llama-3.1-8B on Tesseract OCR | Qwen2-VL-7B (main) | MM | n/a | search snippet only |
| N5 | "What the Reranker Sees" (Trident) 2608.14841 | MMLB (+1 unnamed) | **BGE-M3** | not named in abstract | MM records | BGE-M3 Recall@20 0.86, F1@5 0.254; ColPali F1@5 0.332 | abstract only |
| N6 | MAGE-RAG 2606.15906 | LDU, MMLB | "Text RAG" baseline (ColBERTv2, 20.43 acc per snippet) | LVLM unnamed | MM | n/a | abstract + snippet |
| N7 | MMDocRAG 2505.16470, NeurIPS'25 D&B | MMDocRAG | 14 retrievers; snippet: BGE, E5, GTE recall@10–20 on MMLB | 60 models; snippet: GPT-4.1 | text + MM | snippet only | abstract + snippet |
| N8 | DocDancer 2601.05163 | MMLB, DocBench | not in abstract | trained open-source agent (names not in abstract) | n/a | n/a | abstract only |
| N9 | AgenticOCR 2602.24134 | snippet: MMLB | – | snippet: Qwen3-VL-8B | visual | n/a | abstract + snippet |

Search result: no new 2025–2026 paper found that pairs a dense text retriever with an open ~8–9B text LLM on MMLB other than those already in the notes (BM.R3, BM.R4, DE.L5) plus N2 (Gemma-3) and the ColBERTv2 + Llama-3.1-8B baseline (BM.R1, N3, N4). Most new work is multimodal.

## 2. Counts
Text retrievers, rows run on MMLB/LDU (1a + 1c): BGE-M3 5 (R3, R4, L5, N2, N5); BM25 5 (R2, R3, R4, C1, L5); ColBERT(v2) 5 (R1, N1, N3, N4, N6); BGE other versions 3 (R2 BGE-Large, C1, N1); E5 3 (C1, N1, N2 mE5); GTE 1 (N1); Contriever 1 (N1).
Across all 52 rows: BM25 11 (adds B5, B6, L2, D2, D9, L6); BGE-M3 9 (adds B5, B6, C2, C14); Contriever 6 (L1, L2, D3, D5, C12, N1); OpenAI embeddings 5 (B3, C5, C9, L1, D7); ColBERT 5; E5 5.
Visual retrievers on MMLB/LDU: ColQwen family 5 (R2, R4, L2, L4, L5); ColPali 4 (R1, C1, N1, N5).
Open readers in text pipelines on MMLB/LDU: Llama-3.1-8B 3 (R1, N3, N4); Qwen3-8B 1 (R4); Qwen3.5-4B/9B/27B 1 (L5); Qwen2.5-VL-32B as text reader 1 (R3); Gemma-3 4–27B 1 (N2). Across all rows Llama-3.1-8B appears 7× (also B6, C2, D5, D8) and Qwen3-8B 3× (R4, C2, L2).
Model sizes: open readers cluster at 7–9B; 27–32B appears as the "larger reader" (L5, R3, C2, N2). Judges are 72B or API models.

## 3. Assessment of our choice
- **bge-m3 is the modal dense text retriever on MMLB.** It is the dense baseline in the two papers closest to our setup: MLDocRAG (BM.R3 Tab. 1, top-5 chunks) and MM-Doc-R1 (BM.R4 Tab. 3, page recall 51.3 at 5 pages, our exact metric shape), and it appears in DE.L5, N2, N5, BM.B5, BM.B6. That makes it a conventional, citable choice. BM.R4 Tab. 3 is the direct comparison number for our K=5 page hit (protocol details differ; recompute rather than quote).
- **A ~8–9B open instruct reader is the norm, and Qwen3.5-9B has a direct precedent.** DE.L5 runs Qwen3.5-9B locally on MMLB/LDU; MM-Doc-R1 uses Qwen3-8B for text RAG and its gold-evidence upper bound (Acc 49.6, BM.R4 Tab. 1); MDocAgent/M3DocRAG/MHier-RAG use Llama-3.1-8B. Caveat to state: DE.L5 §4.3 finds agent loops lose to static top-5 at ≤ 9B, so our LLM decomposition step is the part a reviewer may doubt, not the reader size.
- **Most likely reviewer request: a BM25 baseline.** It is reported next to BGE-M3 in every MMLB text comparison (BM.R2, R3, R4, B5, L5), costs nothing, and results conflict: BGE-M3 > BM25 on page recall (R4: 51.3 vs 42.0) but BM25 ≥ BGE-m3 on answer accuracy in R3 (MMLB 36.8 vs 36.0; LDU 39.5 vs 36.8).
- **Second request: a visual retriever (ColPali/ColQwen) as reference.** It leads page recall (R4 ColQwen 65.4; B5 ColPali MRR 67.4; N1 visual > text). Justify scope as text-only, cite these numbers as an upper reference, and note BM.B5 Tab. 5 where BGE-M3 nearly matches ColPali on text-evidence questions (66.4 vs 68.7). Third, smaller: a cross-encoder rerank control (DE.L5 Tab. 2: one rerank ≈ multi-stage LLM pipeline) and a 27–32B reader point (L5, R3).
- e5-large-v2 and gte-large as dispersion probes are consistent with the literature: E5/BGE/GTE are exactly the text retrievers MMDocIR (N1) benchmarks on MMLB-derived pages, and E5 is a baseline in CH.C1. State that MMDocIR found VLM-generated text beats OCR text for retrieval (N1 abstract), so PyMuPDF text is a lower bound for figure/table evidence.

## 4. Benchmarks used alongside MMLB (extension candidates)
| Benchmark | Used with MMLB in | Text-layer / parsing note | License (as checked) |
|---|---|---|---|
| LongDocURL (396 docs, 2,325 Q, 50–150 pp) | R1, R2, R3, R4 (train), C1, L2, L4, L5, N3, N6 | PyMuPDF text works but trails Docmind by ≥25 pts for API models (BM.B2 Tab. 4); only 2 unanswerable | HF card `dengchao/LongDocURL`: apache-2.0 (rights of underlying PDFs not checked) |
| MMDocIR | N1 (built from MMLB + DocBench) | adds page- and layout-level retrieval labels; retrieval-only extension of the same PDFs | not verified (paper's arXiv page is CC BY-NC-SA 4.0; dataset licence not read) |
| DocBench (229 PDFs, 1,102 Q, 11.3% unanswerable) | N8; source of N1 | paper's own pipeline uses fitz text (BM.B4) | n/n |
| FinanceBench (SEC filings, page-numbered evidence) | C3, C7, OHRBench source | PyMuPDF among parsers in C7; filings up to ~250 pp | HF `PatronusAI/financebench`: cc-by-nc-4.0 (open 150-Q sample) |
| PaperTab / PaperText / FetaTab | R1, L2, L4 | n/n | n/n |
| DUDE, MP-DocVQA, SlideVQA | R2, C1, C8 | primary papers not read (BM §1) | n/n |
| M-LongDoc (210 pp avg) | B5 only | PyMuPDF text + detected figures/tables | n/n |
| FinRAGBench-V | C13 | n/n | n/n |
MMLB itself: HF card `yubo2333/MMLongBench-Doc` lists no licence tag (checked 2026-12-01); confirm before redistributing PDFs or derived text.
