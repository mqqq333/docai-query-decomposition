1. NOVELTY (RELATIVE TO CHEN ET AL. 2025 AND ALOTEIBI 2026)

Yes, bringing H1/H1b + M4 into the main paper adds a distinct mechanistic contribution, provided you frame it as a causal-chain dissociation ("sub-questions aim slightly better on dispersed pages, yet fail to recover more of them") rather than a standalone null slope.

How it differs from prior work:
- Relative to Chen et al. 2025 (AMER): Chen et al. study open-domain multi-answer retrieval over independent Wikipedia/synthetic passages using an end-to-end contrastively trained multi-vector query encoder, showing larger gains as target embeddings diverge. Your result tests whether that geometric advantage transfers to zero-shot LLM query decomposition over a frozen dense retriever (bge-m3) within single long PDFs, controlling for query count (P2m). You show that the first geometric link holds weakly (M4a: r(X, Delta_sub) = +0.135), but zero-shot prompt decomposition does not convert target dispersion into higher top-5 recovery (M4b) or larger net page-hit gains (H1/H1b).
- Relative to Aloteibi 2026: Aloteibi manipulates binary chunk-boundary splitting (contiguous vs. rearranged evidence across fixed chunks) and evaluates uncontrolled query decomposition as a black-box remedy (finding overall null/harmful effects). Your analysis varies continuous cross-page semantic distance (X) on naturally occurring multi-page questions, isolates content decomposition from multi-query count via matched paraphrases (P3 - P2m), and separates query-page alignment (Delta_sub) from rank-cutoff recovery.

What claim the data strictly support:
- Across 927 natural multi-page PDF questions on two benchmarks (under bge-m3, structure chunking, max-score fusion, K = 5), cross-page semantic dispersion X (P15-P85: 0.060-0.144 cosine distance) does not meaningfully moderate the page-hit gain of zero-shot LLM decomposition over single-query retrieval (H1: -0.8 pp, SE 1.1 in DeepSeek; -0.2 pp, SE 1.3 in Qwen) or over count-matched paraphrasing (H1b: -0.4 pp, SE 1.1; +0.1 pp, SE 1.1), ruling out moderation effects >= 5 pp across the P15-P85 span.
- Mechanistically, greater dispersion weakly increases sub-question relative closeness to P2-missed evidence pages (M4a: r = +0.135 [+0.055, +0.206]), but the effect is too small to raise missed-page recovery across X terciles (M4b: 8.0% / 8.7% / 6.3%), explaining why Chen et al.'s trained multi-embedding scaling with target diversity does not carry over automatically to zero-shot prompt decomposition in long-PDF RAG.

What claim the data do NOT support:
- That retrieval geometry or max-score fusion cannot reward decomposition more on distant pages in principle. Your own synthetic 2-page positive control proves the opposite on clean two-fact conjunctions (+6.2 pp on far pairs vs. +1.3 pp on near pairs). The null moderation is a property of naturalistic multi-page document questions (narrow within-document X, frequent non-decomposable queries, within-document distractor competition), not a universal law of decomposition.
- That dispersion has no moderating effect at larger page budgets (K > 5), with cross-encoder reranking, on visual/chart evidence, or with contrastively trained query generators.
- That dispersion hurts decomposition on MMLongBench-Doc specifically (the -4.9 / -6.1 pp point estimates on n = 136 have wide CIs, and the dataset-by-X interaction does not replicate in DeepSeek, p = 0.44).


2. PLACEMENT: WHICH NARRATIVE WORKS BEST AND WHY

Verdict: Option (b) — Mechanism first (RQ1-RQ3), followed by Dispersion + M4 as the final RQ / mechanistic boundary condition (RQ4) — is substantially stronger than (a) or (c).

Why (b) wins:
1. Protects against floor-effect skepticism: Because overall page-hit gains are modest (P3 - P2 = +1.6 pp; P3 - P2m = +1.1 pp [-0.1, +2.4]), opening with a null interaction (Option a) invites reviewers to dismiss the paper at paragraph 2 ("you found no moderation because your main effect is barely 1 pp"). Leading with M2 (page turnover vs. retention: 4.25 vs. 4.51 retained pages) and M1 (doubled missed-page recovery at equal closeness: 6.3% vs. 3.1%) anchors the paper in clean, experimental, within-question effects that replicate tightly across both LLMs.
2. Earns the dispersion question organically: Once RQ1-RQ3 show that decomposition works by steering sub-questions closer to missed pages (H3) and swapping new pages into the top 5 (M2), a reader naturally predicts that gains should grow when gold pages sit far apart. RQ4 tests that direct corollary—and M4 immediately explains why it fails instead of leaving a dead-end null.
3. Turns the positive control from a contradiction into an insight: Under Option (a), showing +6.2 pp (far) vs. +1.3 pp (near) on synthetic questions in Section 3.1 directly undercuts the opening hook ("dispersion doesn't matter"). Under Option (b), the contrast between synthetic 2-page conjunctions (+6.2 vs. +1.3 pp) and natural multi-page questions (-0.8 pp slope) becomes the punchline of RQ4: the pipeline can exploit dispersion when questions are clean two-topic conjunctions, but natural PDF questions rarely supply a strong enough X -> Delta_sub signal.
4. Why not (c): Treating mechanism and dispersion as two parallel tracks splits a causal experiment (query type manipulation) and an observational moderator (X) into disjoint halves with unequal evidentiary weight.


3. CONCRETE OUTLINE

Title options (English, with matching Chinese phrasing if the draft remains in Chinese):
- Option 1: Paraphrases Reinforce, Sub-Questions Replace: How Query Decomposition Changes Long-Document Retrieval—and Why Scattered Evidence Gains No Extra Benefit
  (换说法加固旧页，拆问题换进新页：长文档检索中问题分解的作用机制与分散边界)
- Option 2: Beyond Query Count: Dissecting Page Turnover, Target Closeness, and the Evidence-Dispersion Limit in Long-PDF Question Decomposition
  (超越查询条数：长文档问题分解中的翻页机制、目标贴近与证据分散边界)
- Option 3: Why Query Decomposition Beats Count-Matched Paraphrasing in Long-Document RAG—Yet Plateaus on Dispersed Evidence
  (问题分解为何优于等量改写却在分散证据上止步：长文档检索的机制解析)

Abstract (5 sentences):
1. Multi-query retrieval via LLM question decomposition simultaneously alters query count and query content, leaving unclear whether its gains in long-document RAG stem from asking more queries or targeting distinct sub-facts—and whether those gains grow when evidence is semantically scattered across pages.
2. Across 927 multi-page questions from MMLongBench-Doc and LongDocURL (308 PDFs) and two query-generating LLMs, we pair decomposition with a per-question count-matched paraphrase control under identical structure-chunk dense retrieval (bge-m3, max-score fusion, top-5 pages).
3. Decomposition consistently improves evidence-page recall over single-query retrieval (+1.6 to +2.1 percentage points) while count-matched paraphrasing yields little gain (+0.4 to +0.7 pp), because paraphrases largely reinforce the original top-5 pages (retaining 4.51/5 pages) whereas sub-questions swap in new candidate pages (retaining 4.25/5).
4. Among evidence pages missed by the original question, sub-questions move closer to missed targets in embedding space than paraphrases and double the recovery rate even when restricted to pages with equal query-to-page closeness (6.3% vs. 3.1%).
5. Crucially, although synthetic two-fact questions confirm larger gains on distant page pairs (+6.2 vs. +1.3 pp), cross-page semantic dispersion does not moderate decomposition's gain on natural benchmark questions (-0.8 pp across the 15th-85th dispersion percentiles, ruling out >= 5 pp effects): dispersion only weakly increases sub-question closeness (r = +0.135), leaving missed-page recovery flat across dispersion terciles.

Introduction paragraph order (5 paragraphs):
- Para 1 (Bottleneck): Long-PDF QA fails primarily at page retrieval (~50% evidence recall at K = 5), motivating multi-query expansion before reading.
- Para 2 (Confound in prior work): Prior decomposition results on long documents conflict (gains in multi-hop QA vs. null/negative in MMLongBench-Doc and chunked RAG), largely because studies compare 1 query against 1 + k queries without separating multi-query redundancy from sub-question targeting.
- Para 3 (Controlled design & core mechanism): Introduce the per-question count-matched paraphrase control (P2m vs. P3 under max-score fusion) to isolate query content, decomposing retrieval gains into top-5 page turnover vs. retention (RQ2) and embedding closeness vs. rank recovery on missed pages (RQ3).
- Para 4 (The dispersion corollary & boundary condition): Pose the natural geometric expectation (motivated by learned multi-vector retrieval, Chen et al. 2025) that decomposition should help most when a question's evidence pages are semantically dispersed—and preview why testing both synthetic conjunctions and natural questions reveals an alignment-to-recovery bottleneck (RQ4).
- Para 5 (Contributions): Bullet the 4 empirical contributions: (1) controlled turnover vs. retention quantification; (2) closeness + equal-closeness recovery advantage; (3) equivalence/null moderation by natural evidence dispersion explained via the M4 dissociation; (4) replication across two benchmarks (927 items) and two LLMs, plus end-to-end QA transfer limits.

List of RQs:
- RQ1 ( Controlled Retrieval Gain): Does LLM question decomposition improve top-5 evidence-page hit rate over single-query retrieval, and over per-question count-matched paraphrasing?
- RQ2 (Top-5 Turnover vs. Retention): How do paraphrasing and decomposition differently reshape the top-5 page set relative to the original query (retention M2 and new-page precision M3)?
- RQ3 (Target Closeness vs. Recovery): Does sub-question closeness to P2-missed evidence pages drive recovery (H3a/b), and does decomposition still recover more missed pages than paraphrasing at matched closeness (M1)?
- RQ4 (Evidence Dispersion Boundary): Does cross-page semantic dispersion X moderate decomposition's page-hit gain (H1/H1b), and how does the X -> sub-question closeness (M4a) -> missed-page recovery (M4b) chain behave as dispersion rises?
(Keep end-to-end QA accuracy and unanswerable abstention as a brief closing subsection §3.6 testing downstream transfer of RQ1-RQ2.)

Where dispersion and M4 appear in Methods and Results:
- Methods: Keep §2.3 defining X (e5-large-v2 pairwise cosine distance, gte-large r = 0.86 check, P15-P85 = 0.060-0.144). In §2.7 under "RQ4 analysis", define BOTH the covariate-adjusted weighted LPM slope across P15-P85 of X (with the 5 pp SESOI equivalence bound) AND M4a/M4b. Keep only the 10-specification sensitivity matrix in Supplement S1.
- Results:
  - §3.1 Positive Control: Report overall P3 - P2m (+3.7 pp, p = 0.029) AND explicitly highlight the far (+6.2 pp) vs. near (+1.3 pp) split as proof that the pipeline detects dispersion-dependent gains when clean two-page conjunctions exist.
  - §3.2 RQ1 (Overall page-hit gains), §3.3 RQ2 (M2 retention, M3 precision), §3.4 RQ3 (H3a/b closeness, M1 equal-closeness recovery).
  - §3.5 RQ4 (Unified Dispersion Subsection — replaces the split between §3.5 and S1): Present one compact table + two paragraphs:
    (i) Outcome moderation (formerly S1): H1 (-0.8 pp, SE 1.1) and H1b (-0.4 pp, SE 1.1) across P15-P85 of X, plus raw X-tercile gains (+2.2 / +1.7 / +0.8 pp), showing 95% CIs rule out the 5 pp SESOI in both arms.
    (ii) Mechanistic diagnosis (M4a + M4b + path arithmetic + contrast with §3.1): Show M4a (r = +0.135) alongside flat M4b tercile recovery (8.0% / 8.7% / 6.3%), show via path multiplication why r = 0.135 x +4.8 pp predicts < 0.7 pp recovery difference, and contrast natural questions with the §3.1 synthetic far/near gap.


4. WHAT MUST BE REPORTED FOR A CREDIBLE NULL (WITHOUT PRE-REGISTRATION LANGUAGE)

1. Equivalence / upper-bound inference rather than "p > .05": Justify the 5.0 pp SESOI across the P15-P85 span of X on compute-cost grounds (k extra LLM calls + k dense searches per item), and report two-sided 95% document-clustered CIs for H1 (DeepSeek: ~[-3.0, +1.4] pp; Qwen: ~[-2.7, +2.3] pp) and H1b (DeepSeek: ~[-2.6, +1.8] pp; Qwen: ~[-2.1, +2.3] pp), noting that the data rule out any positive moderation >= 2.5-3.0 pp—well inside the 5 pp SESOI—alongside raw X-tercile differences (+2.2 / +1.7 / +0.8 pp) to rule out non-linear thresholds.
2. Instrument sensitivity on the exact same dispersion axis: Pair the natural-question null with the synthetic positive control's far (+6.2 pp) vs. near (+1.3 pp) gap, and report the P15/median/P85 of X on the synthetic near and far pairs right next to the natural benchmark X distribution (P15 = 0.060, P85 = 0.144, plus min/median/max/SD) so readers see both that the ruler works and how narrow natural within-PDF dispersion is.
3. Explicit path-product arithmetic (M4a x H3a): Show quantitatively that the null moderation is internally consistent with RQ3 rather than an anomaly: a P15-to-P85 shift in X moves Delta_sub by only r = 0.135 of Delta_sub's dispersion (M4a), and a full P15-to-P85 shift in Delta_sub raises missed-page recovery by +4.8 pp in DeepSeek (+11.7 pp in Qwen; H3a); their product predicts only 0.135 x 4.8 = +0.65 pp on missed-page recovery (~+0.3 pp on overall page hit given the 45.7% P2 miss rate; +1.3 pp recovery / ~+0.6 pp overall page hit in Qwen).
4. De-confounding and unsplit-query (k >= 2) disaggregation: Report (a) covariate controls in the LPM (evidence-page count n_ev, table indicator, document length, dataset—addressing Aloteibi's finding that evidence count confounds dispersion), (b) encoder independence of X (e5-large-v2 vs. gte-large, r = 0.86), and (c) the H1/H1b slope restricted to questions where the LLM actually decomposes (k >= 2), alongside the Qwen arm (which splits >80% of items yet gives H1 = -0.2 pp, H1b = +0.1 pp).
5. Per-benchmark estimates + one-line robustness bounds: Report LongDocURL (n = 791: -0.3 pp DeepSeek, +0.6 pp Qwen) and MMLongBench-Doc (n = 136: -4.9 pp DeepSeek, -6.1 pp Qwen, with 95% CIs showing imprecision) separately, and state in one sentence that across 10 sensitivity checks (gte-large X, non-table items, n_ev <= 5, unweighted, temperature-0.7 runs) all H1/H1b estimates stay within [-1.7, +1.6] pp.


5. MAIN RISKS WITH REVIEWERS AND ONE-SENTENCE PRE-EMPTIONS

1. Risk — Small-main-effect / floor dismissal ("P3 - P2m is only +1.1 pp [-0.1, +2.4], so testing moderation of a near-zero gain is vacuous"):
   Pre-emption: "Rather than claiming decomposition is a large retrieval silver bullet, our goal is precisely to explain why its net page-hit gain is modest (+1.6 to +2.1 pp over P2; +1.1 to +1.4 pp over P2m) despite substantial query-level turnover—showing that high missed-page difficulty (>90% unrecovered) and weak dispersion coupling cap its upside on natural PDFs."

2. Risk — Dilution from unsplit queries ("DeepSeek outputs k = 1 on 473/927 items, mechanically zeroing out P3 - P2m on half the dataset and flattening the X slope"):
   Pre-emption: "Because single-query outputs (k = 1 on 51% of items in DeepSeek) could mechanically attenuate moderation, we verify both that restricting to multi-part decompositions (k >= 2) leaves the dispersion slope near zero and that Qwen3.5-9B—which decomposes >83% of items into k >= 2 sub-questions—likewise yields null moderation (-0.2 pp and +0.1 pp)."

3. Risk — Apparent self-contradiction between §3.1 and §3.5 ("Your positive control shows +6.2 pp on far pages vs. +1.3 pp on near pages, contradicting your claim that dispersion does not moderate gains"):
   Pre-emption: "Our synthetic two-page conjunctions establish that dense retrieval with max-score fusion can yield larger gains on distant pages when a question cleanly conjoins two separable facts (+6.2 vs. +1.3 pp), whereas RQ4 shows that naturalistic multi-page benchmark questions rarely exhibit such clean semantic separability (r(X, Delta_sub) = 0.135)."

4. Risk — Compression of X by full-page boilerplate and LongDocURL's ~30-page windowing ("Your X metric averages target clauses with shared document boilerplate and 85% of items come from windowed LongDocURL generation, artificially restricting X"):
   Pre-emption: "We explicitly report the narrow empirical span of page-level cosine distance within single PDFs (P15-P85: 0.060-0.144), disaggregate LongDocURL (30-page generation windows) from full-document MMLongBench-Doc, confirm metric stability with gte-large (r = 0.86), and scope our conclusion to within-document page dispersion rather than cross-corpus diversity."

5. Risk — Noisy churn vs. downstream QA value ("Swapped-in pages have insignificant precision gains [M3: 14.2% vs. 12.3%] and P3 trails P2m on LongDocURL QA score [51.9 vs. 53.5], making page turnover look like unhelpful noise"):
   Pre-emption: "Page turnover acts as a recall-oriented exploration mechanism whose downstream payoff depends on question type: it improves end-to-end accuracy on multi-fact numerical/table synthesis in MMLongBench-Doc (+4.5 pp over paraphrases) while adding mild distractor noise on LongDocURL's binary and title-locating items where single-page context already suffices."
