# Confirmatory analysis (theory.md v1); P2m / P3 fusion: rrf (pre-registered RRF)

- 927 questions / 308 docs / 2487 evidence pages; rep 0; X_e5 question-level X15 / X85 = 0.060 / 0.144 (span 0.084); WCR-t CR1 Rademacher B = 9999, seed 20261202; SESOI 0.05

## Pre-registered decisions

| test | effect (pp) | CR1 SE | p_sup | Holm threshold | p_fal | outcome |
|---|---|---|---|---|---|---|
| H1 (P3 - P2) | -0.8 | 1.8 | 0.6708 | stopped | 0.0008 | **falsified** |
| H1b (P3 - P2m) | -0.1 | 1.9 | 0.5236 | stopped | 0.0027 | **falsified** |
| H3 (relative; p = max(a, b)) | (a) +7.5; (b) mean +0.030 | | 0.0635 (a 0.0052, b 0.0635) | 0.0167 | a 0.8272, b lower 0.9366 (each vs .025) | **inconclusive** |

Predicted d at X85 (covariates at weighted means; descriptive, 95% CR1 interval): H1 -2.2 pp [-5.0, +0.5]; H1b -3.0 pp [-5.6, -0.4].

Nominal levels; simulated size of the support test ~0.056 at .05 and ~0.021 at Holm .0167 (size_check_covariates_cr1_*.md); H3(a) falsification simulated 0.037-0.043 at nominal .025.

## H3 measures

| measure | missed pages | undefined (excluded) | docs | fallback | (a) effect pp | p_sup a | p_fal a | (b) mean | p_sup b | lower p b |
|---|---|---|---|---|---|---|---|---|---|---|
| rel (primary) | 1286 | 10 | 255 | 70 | +7.5 | 0.0052 | 0.8272 | +0.0297 | 0.0635 | 0.9366 |
| raw (secondary) | 1296 | 0 | 256 | 70 | +1.9 | 0.2078 | 0.0991 | -0.0016 | 0.9651 | 0.0350 |
| rel, sensitivity: weight 1/missed pages | 1286 | | 255 | 70 | +7.5 | 0.0049 | 0.8317 | +0.0290 | 0.0572 | 0.9429 |
| rel, sensitivity: + query-original distance covariate | 1286 | | 255 | 70 | +7.0 | 0.0076 | 0.7828 | +0.0297 | 0.0635 | 0.9366 |

H3(a) logistic robustness (relative measure; recovery at dsim_sub 85th vs 15th pct, 95% doc-cluster bootstrap B = 999): +6.7 pp [+2.1, +11.7].

H3 measure note (theory.md, H3 measure section). Why: raw cosine has two opposite biases - short sub-questions have lower cosine to every page, and the max over k more diverse queries is higher for any page; retrieval depends only on within-document ranks, so z-scoring within the document removes the first and centring on the question's non-evidence pages removes the second. When: the document-relative measure was adopted after the raw-cosine practice pilot had shown (b) negative (lower-tail p = 0.021); it was computed on the practice docs only after being written into theory.md and code. Raw cosine is the pre-registered secondary measure. Simulated error rates of the falsification rules (nominal .025 each): (a) 0.037-0.043 at delta = SESOI; (b) 0.063 at a true mean of 0 (skewed paired difference); the combined H3 'falsified' error rate at the boundary can therefore reach about 0.1 (h3_power_rademacher_rel.md).

## Page hit rates (rep 0, 1/n_ev weighted)

| dataset | P1 | P2 | P2m | P3 | B25 |
|---|---|---|---|---|---|
| MMLongBench-Doc | 0.503 | 0.536 | 0.517 | 0.531 | 0.465 |
| LongDocURL | 0.498 | 0.544 | 0.561 | 0.523 | 0.501 |
| all | 0.499 | 0.543 | 0.554 | 0.524 | 0.495 |

## Dataset heterogeneity and robustness (reported only; same pooled span)

| check | ref | questions | docs | effect (pp) | CR1 SE | p_sup | p_fal | two-sided p |
|---|---|---|---|---|---|---|---|---|
| MMLongBench-Doc only | P2 | 136 | 62 | -4.2 | 3.1 | 0.8924 | 0.0028 | 0.2154 |
| LongDocURL only | P2 | 791 | 246 | -0.5 | 2.0 | 0.5902 | 0.0039 | 0.8198 |
| dataset x X interaction (LongDocURL - MMLongBench-Doc slope) | P2 | 927 | 308 | +0.9 | 3.9 | 0.4041 | 0.1536 | 0.8082 |
| unweighted | P2 | 927 | 308 | -0.7 | 1.6 | 0.6653 | 0.0004 | 0.6696 |
| n_ev <= 5 | P2 | 885 | 302 | -0.6 | 1.9 | 0.6093 | 0.0017 | 0.7816 |
| X = gte | P2 | 927 | 308 | -1.5 | 1.6 | 0.8228 | 0.0001 | 0.3546 |
| no table source | P2 | 613 | 239 | +0.0 | 2.6 | 0.4961 | 0.0299 | 0.9922 |
| X = table-free page text | P2 | 927 | 308 | -0.8 | 1.9 | 0.6701 | 0.0009 | 0.6600 |
| LLM rep 1 | P2 | 927 | 308 | +0.0 | 1.6 | 0.4979 | 0.0012 | 0.9958 |
| LLM rep 2 | P2 | 927 | 308 | -2.0 | 1.7 | 0.8773 | 0.0002 | 0.2456 |
| equal token budget (D4) | P2 | 927 | 308 | -0.4 | 1.9 | 0.5924 | 0.0015 | 0.8154 |
| MMLongBench-Doc only | P2m | 136 | 62 | -6.4 | 3.1 | 0.9712 | 0.0005 | 0.0578 |
| LongDocURL only | P2m | 791 | 246 | +0.6 | 2.1 | 0.3904 | 0.0183 | 0.7808 |
| dataset x X interaction (LongDocURL - MMLongBench-Doc slope) | P2m | 927 | 308 | +4.7 | 3.5 | 0.1001 | 0.4610 | 0.2002 |
| unweighted | P2m | 927 | 308 | +0.0 | 1.7 | 0.4944 | 0.0018 | 0.9888 |
| n_ev <= 5 | P2m | 885 | 302 | +0.2 | 1.9 | 0.4652 | 0.0060 | 0.9304 |
| X = gte | P2m | 927 | 308 | +0.7 | 1.6 | 0.3244 | 0.0034 | 0.6488 |
| no table source | P2m | 613 | 239 | +1.2 | 2.5 | 0.3190 | 0.0708 | 0.6380 |
| X = table-free page text | P2m | 927 | 308 | -0.4 | 1.9 | 0.5916 | 0.0020 | 0.8170 |
| LLM rep 1 | P2m | 927 | 308 | +0.2 | 1.7 | 0.4573 | 0.0031 | 0.9146 |
| LLM rep 2 | P2m | 927 | 308 | -1.1 | 1.6 | 0.7496 | 0.0003 | 0.5010 |
| equal token budget (D4) | P2m | 927 | 308 | +0.5 | 1.9 | 0.4033 | 0.0110 | 0.8066 |

## Logistic + marginal standardisation (v0.3 estimator; robustness, 95% doc-cluster bootstrap, B = 999)

| ref | effect (pp) | 95% interval |
|---|---|---|
| P2 | -1.0 | [-4.4, +2.7] |
| P2m | +0.2 | [-3.2, +3.7] |
