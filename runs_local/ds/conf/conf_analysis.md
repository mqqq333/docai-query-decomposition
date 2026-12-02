# Confirmatory analysis (theory.md v1); P2m / P3 fusion: max (D11 fix; primary only if positive-control batch 3 passed)

- 927 questions / 308 docs / 2487 evidence pages; rep 0; X_e5 question-level X15 / X85 = 0.060 / 0.144 (span 0.084); WCR-t CR1 Rademacher B = 9999, seed 20261202; SESOI 0.05

## Pre-registered decisions

| test | effect (pp) | CR1 SE | p_sup | Holm threshold | p_fal | outcome |
|---|---|---|---|---|---|---|
| H1 (P3 - P2) | -0.8 | 1.1 | 0.7599 | stopped | 0.0001 | **falsified** |
| H1b (P3 - P2m) | -0.4 | 1.1 | 0.6483 | 0.0250 | 0.0001 | **falsified** |
| H3 (relative; p = max(a, b)) | (a) +4.8; (b) mean +0.044 | | 0.0162 (a 0.0162, b 0.0038) | 0.0167 | a 0.4537, b lower 0.9963 (each vs .025) | **supported** |

Predicted d at X85 (covariates at weighted means; descriptive, 95% CR1 interval): H1 +1.2 pp [-0.4, +2.7]; H1b +0.9 pp [-0.5, +2.3].

Nominal levels; simulated size of the support test ~0.056 at .05 and ~0.021 at Holm .0167 (size_check_covariates_cr1_*.md); H3(a) falsification simulated 0.037-0.043 at nominal .025.

## H3 measures

| measure | missed pages | undefined (excluded) | docs | fallback | (a) effect pp | p_sup a | p_fal a | (b) mean | p_sup b | lower p b |
|---|---|---|---|---|---|---|---|---|---|---|
| rel (primary) | 1286 | 10 | 255 | 0 | +4.8 | 0.0162 | 0.4537 | +0.0444 | 0.0038 | 0.9963 |
| raw (secondary) | 1296 | 0 | 256 | 0 | +4.8 | 0.0100 | 0.4448 | +0.0006 | 0.2377 | 0.7624 |
| rel, sensitivity: weight 1/missed pages | 1286 | | 255 | 0 | +4.5 | 0.0174 | 0.4072 | +0.0468 | 0.0023 | 0.9978 |
| rel, sensitivity: + query-original distance covariate | 1286 | | 255 | 0 | +4.3 | 0.0225 | 0.3679 | +0.0444 | 0.0038 | 0.9963 |

H3(a) logistic robustness (relative measure; recovery at dsim_sub 85th vs 15th pct, 95% doc-cluster bootstrap B = 999): +4.6 pp [+0.6, +8.0].

H3 measure note (theory.md, H3 measure section). Why: raw cosine has two opposite biases - short sub-questions have lower cosine to every page, and the max over k more diverse queries is higher for any page; retrieval depends only on within-document ranks, so z-scoring within the document removes the first and centring on the question's non-evidence pages removes the second. When: the document-relative measure was adopted after the raw-cosine practice pilot had shown (b) negative (lower-tail p = 0.021); it was computed on the practice docs only after being written into theory.md and code. Raw cosine is the pre-registered secondary measure. Simulated error rates of the falsification rules (nominal .025 each): (a) 0.037-0.043 at delta = SESOI; (b) 0.063 at a true mean of 0 (skewed paired difference); the combined H3 'falsified' error rate at the boundary can therefore reach about 0.1 (h3_power_rademacher_rel.md).

## Page hit rates (rep 0, 1/n_ev weighted)

| dataset | P1 | P2 | P2m | P3 | B25 |
|---|---|---|---|---|---|
| MMLongBench-Doc | 0.503 | 0.536 | 0.535 | 0.557 | 0.465 |
| LongDocURL | 0.498 | 0.544 | 0.549 | 0.559 | 0.501 |
| all | 0.499 | 0.543 | 0.547 | 0.558 | 0.495 |

## Dataset heterogeneity and robustness (reported only; same pooled span)

| check | ref | questions | docs | effect (pp) | CR1 SE | p_sup | p_fal | two-sided p |
|---|---|---|---|---|---|---|---|---|
| MMLongBench-Doc only | P2 | 136 | 62 | -4.9 | 3.6 | 0.8911 | 0.0089 | 0.2180 |
| LongDocURL only | P2 | 791 | 246 | -0.3 | 1.2 | 0.5861 | 0.0001 | 0.8280 |
| dataset x X interaction (LongDocURL - MMLongBench-Doc slope) | P2 | 927 | 308 | +3.9 | 3.7 | 0.1518 | 0.3917 | 0.3036 |
| unweighted | P2 | 927 | 308 | -0.3 | 1.0 | 0.6162 | 0.0001 | 0.7678 |
| n_ev <= 5 | P2 | 885 | 302 | -0.8 | 1.2 | 0.7547 | 0.0001 | 0.4908 |
| X = gte | P2 | 927 | 308 | -1.7 | 1.0 | 0.9503 | 0.0001 | 0.0996 |
| no table source | P2 | 613 | 239 | -0.6 | 1.1 | 0.6926 | 0.0001 | 0.6150 |
| X = table-free page text | P2 | 927 | 308 | -0.1 | 1.1 | 0.5316 | 0.0001 | 0.9370 |
| LLM rep 1 | P2 | 927 | 308 | -0.6 | 1.0 | 0.7025 | 0.0001 | 0.5952 |
| LLM rep 2 | P2 | 927 | 308 | -0.3 | 1.1 | 0.5915 | 0.0001 | 0.8172 |
| equal token budget (D4) | P2 | 927 | 308 | -1.7 | 1.1 | 0.9407 | 0.0001 | 0.1188 |
| MMLongBench-Doc only | P2m | 136 | 62 | -3.8 | 3.8 | 0.8200 | 0.0212 | 0.3602 |
| LongDocURL only | P2m | 791 | 246 | +0.0 | 1.1 | 0.4943 | 0.0001 | 0.9886 |
| dataset x X interaction (LongDocURL - MMLongBench-Doc slope) | P2m | 927 | 308 | +3.0 | 3.9 | 0.2217 | 0.3147 | 0.4434 |
| unweighted | P2m | 927 | 308 | -0.1 | 1.0 | 0.5275 | 0.0001 | 0.9452 |
| n_ev <= 5 | P2m | 885 | 302 | -0.3 | 1.1 | 0.6266 | 0.0001 | 0.7470 |
| X = gte | P2m | 927 | 308 | -0.3 | 1.0 | 0.6251 | 0.0001 | 0.7500 |
| no table source | P2m | 613 | 239 | -0.3 | 1.2 | 0.6189 | 0.0001 | 0.7624 |
| X = table-free page text | P2m | 927 | 308 | +0.5 | 1.1 | 0.3090 | 0.0001 | 0.6180 |
| LLM rep 1 | P2m | 927 | 308 | -0.2 | 0.8 | 0.5852 | 0.0001 | 0.8298 |
| LLM rep 2 | P2m | 927 | 308 | +0.2 | 1.1 | 0.4150 | 0.0001 | 0.8300 |
| equal token budget (D4) | P2m | 927 | 308 | -0.7 | 1.0 | 0.7423 | 0.0001 | 0.5156 |

## Logistic + marginal standardisation (v0.3 estimator; robustness, 95% doc-cluster bootstrap, B = 999)

| ref | effect (pp) | 95% interval |
|---|---|---|
| P2 | -1.1 | [-3.4, +1.0] |
| P2m | -1.1 | [-3.3, +1.1] |
