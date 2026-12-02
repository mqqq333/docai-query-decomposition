1. Novelty and placement

**Choose (b). Bring dispersion into the main text as the final research question.** The strongest finding is that, at a five-page budget, paraphrases retain 0.26 more of the original pages than sub-questions do. Dispersion then answers a natural follow-up: can we predict which questions benefit from that extra turnover? Opening with dispersion would make the paper hinge on a prediction that neither cited study directly makes for this pipeline. Giving the findings equal billing would obscure the distinction between an observed change in page selection and a proposed predictor of its benefit.

Relative to Chen et al., the contribution is a **test of transfer**. The positive dispersion–gain relationship reported for learned multi-query retrieval over Wikipedia passages did not carry over at the specified magnitude to prompted decomposition over PDF pages. Several things change together, including the query generator, retrieval unit, corpus, and fusion procedure, so the comparison cannot identify which change matters. Relative to Aloteibi, the addition is a continuous measure of *semantic distance* between annotated pages and a query-count-matched paraphrase comparison. Binary fragmentation and semantic distance answer different questions. Neither page-number separation nor the number of reasoning steps is measured by X.

The defensible claim is narrow: **in the pooled sample, the estimates rule out a 5-percentage-point increase in decomposition’s relative page recall from the 15th to the 85th percentile of X under the fitted linear model.** Smaller effects, nonlinear relationships, and benchmark-specific effects remain plausible. M4 adds a descriptive observation: greater dispersion was weakly associated with closer sub-questions on missed pages, without a corresponding upward trend in observed recovery.

2. Concrete outline

**Title options**

- How Sub-questions and Paraphrases Change Top-Five Evidence Retrieval in Long PDFs
- Query Decomposition Changes More Retrieved Pages: Does Evidence Dispersion Predict the Gain?

**Abstract.** We compare original questions, matched paraphrases, and generated sub-questions on 927 multi-page questions from two long-PDF benchmarks, with each pipeline returning five pages. With DeepSeek-generated queries, paraphrases retained 4.51 of the original five pages on average and sub-questions retained 4.25. Sub-questions improved evidence-page recall by 1.6 percentage points over the original question and by an estimated 1.1 points over matched paraphrases (95% interval −0.1 to +2.4). Among missed evidence pages with similar measured query–page closeness, sub-questions recovered 6.3% and paraphrases recovered 3.1%. Across the central 70% of measured evidence dispersion, both generator arms ruled out a 5-point increase in relative recall, even though sub-questions tended to move closer to missed pages at higher dispersion.

**Introduction order.** Start with the five-page budget: every new page displaces another, so turnover can help or hurt. Introduce matched paraphrases to distinguish the effect of changing query content from the effect of adding queries. Introduce closeness as one measurable explanation for recovery. End with dispersion as a candidate predictor of *when turnover pays off*, using Chen and Aloteibi to motivate that question.

**RQs and Results order**

1. How much does each query strategy change evidence-page recall? Lead with both paired contrasts and their intervals.
2. Which original pages survive, and what replaces them? Present M2 alongside M3 so readers see that greater turnover is established while higher evidence yield per incoming page is uncertain.
3. How does measured query–page closeness relate to recovery of missed evidence? Present H3 and M1 here.
4. Does the relative recall gain increase with semantic dispersion? Lead with H1/H1b in both arms. Follow with M4a/M4b as diagnostics on missed pages. Close with a short downstream paragraph giving the answer-score contrasts and identifying the query generator and reader.

3. What the dispersion result needs in the main text

- **Define the scale and the decision.** X is mean pairwise cosine distance between evidence-page embeddings. Its 15th and 85th percentiles are 0.060 and 0.144; these are central quantiles, not the full observed range. Give the full range and show the distribution by benchmark. Explain why a 5-point change in *relative recall across that span* would matter at K=5. Distinguish the cost of generating a list of k queries from k separate generation calls.
- **Show the uncertainty against the bound.** For P3−P2 and P3−P2m respectively, the estimated changes are −0.8 and −0.4 points for DeepSeek, and −0.2 and +0.1 for Qwen. Plot their document-clustered intervals with reference lines at zero and +5. Give the exact upper confidence bounds used to exclude +5. A claim of equivalence within ±5 would also require testing the lower bound. Show both contrasts by benchmark with intervals: the P3−P2 estimates around −5 to −6 on MMLongBench-Doc deserve visibility alongside the near-zero LongDocURL estimates.
- **Put M4 on a commensurate scale.** For the illustrative path calculation, estimate the change in Δ_sub from X₁₅ to X₈₅ on the same missed-page sample, then multiply by the H3(a) recovery slope per unit of Δ_sub. Multiplying the reported correlation, 0.135, by the reported 4.8-point percentile contrast gives 0.65 numerically, but mixes scales. Report “about 0.6 points” only if the aligned calculation yields it; bootstrap both steps together by document. Even then, the product concerns gross recovery among P2 misses. H1/H1b concern net recall, which also depends on evidence displaced and on the comparator.
- **Give M4b an interval.** DeepSeek recovery was 8.0%, 8.7%, and 6.3% across terciles. Report the high-minus-low contrast of −1.7 points with its clustered interval. “No observed increase” is justified descriptively; “flat within ±3 points” requires an interval supporting that bound.

4. Reviewer risks and one-sentence pre-emption for each

- **Turnover mistaken for better retrieval.** Report annotated evidence entering and leaving the top five per question, since their difference gives the net recall change after dividing by the question’s evidence-page count.
- **Closeness mistaken for a causal mechanism.** Describe M1 as a recovery contrast within a tolerance on an E5 whole-page proxy, show sensitivity to that tolerance, and acknowledge that BGE ranks competing chunks at the cutoff.
- **A shared encoder inflates M4a.** Recalculate X with GTE while retaining E5 for closeness and report the resulting correlation and interval.
- **“Decomposition” overstates the intervention.** Call P3 the sub-question *prompt* throughout and show results for k=1 and k≥2, since 473 of 927 DeepSeek outputs contained only one generated query.
- **A benchmark or retrieval setting drives the conclusion.** Show benchmark-specific X support and estimates, identify LongDocURL’s roughly 30-page construction windows, and scope the headline to max fusion at K=5 unless the turnover result survives RRF and nearby K values.
- **Reporting inconsistencies undermine the page-level analysis.** Reconcile the two Qwen k=1 counts (136 versus 157) and distinguish all P2 misses from misses eligible for closeness analysis, since the underlying P2 ranking is shared across arms.