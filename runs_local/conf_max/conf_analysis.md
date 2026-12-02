# Confirmatory analysis (theory.md v1); P2m / P3 fusion: max (D11 fix; primary only if positive-control batch 3 passed)

- 927 questions / 308 docs / 2487 evidence pages; rep 0; X_e5 question-level X15 / X85 = 0.060 / 0.144 (span 0.084); WCR-t CR1 Rademacher B = 9999, seed 20261202; SESOI 0.05

## Pre-registered decisions

| test | effect (pp) | CR1 SE | p_sup | Holm threshold | p_fal | outcome |
|---|---|---|---|---|---|---|
| H1 (P3 - P2) | -0.2 | 1.3 | 0.5590 | stopped | 0.0002 | **falsified** |
| H1b (P3 - P2m) | +0.1 | 1.1 | 0.4655 | stopped | 0.0001 | **falsified** |
| H3 (relative; p = max(a, b)) | (a) +11.7; (b) mean +0.030 | | 0.0635 (a 0.0001, b 0.0635) | 0.0167 | a 0.9945, b lower 0.9366 (each vs .025) | **inconclusive** |

Predicted d at X85 (covariates at weighted means; descriptive, 95% CR1 interval): H1 +2.0 pp [-0.1, +4.0]; H1b +1.4 pp [-0.3, +3.1].

Nominal levels; simulated size of the support test ~0.056 at .05 and ~0.021 at Holm .0167 (size_check_covariates_cr1_*.md); H3(a) falsification simulated 0.037-0.043 at nominal .025.

## H3 measures

| measure | missed pages | undefined (excluded) | docs | fallback | (a) effect pp | p_sup a | p_fal a | (b) mean | p_sup b | lower p b |
|---|---|---|---|---|---|---|---|---|---|---|
| rel (primary) | 1286 | 10 | 255 | 70 | +11.7 | 0.0001 | 0.9945 | +0.0297 | 0.0635 | 0.9366 |
| raw (secondary) | 1296 | 0 | 256 | 70 | +9.3 | 0.0001 | 0.9712 | -0.0016 | 0.9651 | 0.0350 |
| rel, sensitivity: weight 1/missed pages | 1286 | | 255 | 70 | +11.9 | 0.0001 | 0.9955 | +0.0290 | 0.0572 | 0.9429 |
| rel, sensitivity: + query-original distance covariate | 1286 | | 255 | 70 | +11.2 | 0.0001 | 0.9933 | +0.0297 | 0.0635 | 0.9366 |

H3(a) logistic robustness (relative measure; recovery at dsim_sub 85th vs 15th pct, 95% doc-cluster bootstrap B = 999): +11.0 pp [+6.6, +15.2].

H3 measure note (theory.md, H3 measure section). Why: raw cosine has two opposite biases - short sub-questions have lower cosine to every page, and the max over k more diverse queries is higher for any page; retrieval depends only on within-document ranks, so z-scoring within the document removes the first and centring on the question's non-evidence pages removes the second. When: the document-relative measure was adopted after the raw-cosine practice pilot had shown (b) negative (lower-tail p = 0.021); it was computed on the practice docs only after being written into theory.md and code. Raw cosine is the pre-registered secondary measure. Simulated error rates of the falsification rules (nominal .025 each): (a) 0.037-0.043 at delta = SESOI; (b) 0.063 at a true mean of 0 (skewed paired difference); the combined H3 'falsified' error rate at the boundary can therefore reach about 0.1 (h3_power_rademacher_rel.md).

## Page hit rates (rep 0, 1/n_ev weighted)

| dataset | P1 | P2 | P2m | P3 | B25 |
|---|---|---|---|---|---|
| MMLongBench-Doc | 0.503 | 0.536 | 0.523 | 0.557 | 0.465 |
| LongDocURL | 0.498 | 0.544 | 0.555 | 0.565 | 0.501 |
| all | 0.499 | 0.543 | 0.550 | 0.564 | 0.495 |

## Dataset heterogeneity and robustness (reported only; same pooled span)

| check | ref | questions | docs | effect (pp) | CR1 SE | p_sup | p_fal | two-sided p |
|---|---|---|---|---|---|---|---|---|
| MMLongBench-Doc only | P2 | 136 | 62 | -6.1 | 3.7 | 0.9371 | 0.0036 | 0.1260 |
| LongDocURL only | P2 | 791 | 246 | +0.6 | 1.4 | 0.3319 | 0.0012 | 0.6638 |
| dataset x X interaction (LongDocURL - MMLongBench-Doc slope) | P2 | 927 | 308 | +6.0 | 3.9 | 0.0721 | 0.5910 | 0.1442 |
| unweighted | P2 | 927 | 308 | -0.2 | 1.1 | 0.5520 | 0.0001 | 0.8962 |
| n_ev <= 5 | P2 | 885 | 302 | +0.0 | 1.4 | 0.4876 | 0.0003 | 0.9752 |
| X = gte | P2 | 927 | 308 | -0.7 | 1.3 | 0.7010 | 0.0002 | 0.5982 |
| no table source | P2 | 613 | 239 | +0.7 | 1.5 | 0.3212 | 0.0024 | 0.6424 |
| X = table-free page text | P2 | 927 | 308 | -0.4 | 1.2 | 0.6475 | 0.0001 | 0.7052 |
| LLM rep 1 | P2 | 927 | 308 | -0.9 | 1.3 | 0.7654 | 0.0001 | 0.4694 |
| LLM rep 2 | P2 | 927 | 308 | -0.8 | 1.4 | 0.7080 | 0.0001 | 0.5842 |
| equal token budget (D4) | P2 | 927 | 308 | -0.7 | 1.4 | 0.6755 | 0.0001 | 0.6492 |
| MMLongBench-Doc only | P2m | 136 | 62 | -11.9 | 3.8 | 0.9949 | 0.0003 | 0.0104 |
| LongDocURL only | P2m | 791 | 246 | +1.6 | 1.1 | 0.0762 | 0.0012 | 0.1524 |
| dataset x X interaction (LongDocURL - MMLongBench-Doc slope) | P2m | 927 | 308 | +11.7 | 3.8 | 0.0049 | 0.9464 | 0.0098 |
| unweighted | P2m | 927 | 308 | +0.5 | 1.0 | 0.3183 | 0.0001 | 0.6366 |
| n_ev <= 5 | P2m | 885 | 302 | +0.3 | 1.2 | 0.4118 | 0.0001 | 0.8236 |
| X = gte | P2m | 927 | 308 | +1.0 | 1.3 | 0.2188 | 0.0015 | 0.4376 |
| no table source | P2m | 613 | 239 | +1.6 | 1.4 | 0.1351 | 0.0062 | 0.2702 |
| X = table-free page text | P2m | 927 | 308 | -1.1 | 1.1 | 0.8329 | 0.0001 | 0.3344 |
| LLM rep 1 | P2m | 927 | 308 | -0.2 | 1.3 | 0.5745 | 0.0001 | 0.8512 |
| LLM rep 2 | P2m | 927 | 308 | -0.7 | 1.4 | 0.6984 | 0.0001 | 0.6034 |
| equal token budget (D4) | P2m | 927 | 308 | -0.6 | 1.2 | 0.6828 | 0.0001 | 0.6346 |

## Logistic + marginal standardisation (v0.3 estimator; robustness, 95% doc-cluster bootstrap, B = 999)

| ref | effect (pp) | 95% interval |
|---|---|---|
| P2 | -0.4 | [-2.8, +2.2] |
| P2m | -0.2 | [-2.4, +2.0] |
