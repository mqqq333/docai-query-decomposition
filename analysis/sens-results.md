# Reviewer sensitivity analyses (exploratory) — 2026-12-02

Source: `../runs_local/sens/sens_dump.json`; 927 questions / 308 docs. Doc-cluster bootstrap B = 1999, seed 20261202; hit = share of evidence pages in the top K (1/n_ev weighting). Fallback questions (Qwen) keep P2m = P3 = P2, as in the main analysis.

Provenance: cluster job 489468 ran `pilot/sens_dump.py` before the ds-review fixes (fallback dtype, mat-vec scoring). Section 0 checks what it can: top-5 evidence-page hits against the main runs, the frozen e5 values, fallback top-5 lists, and BGE rank <= 5 vs top-5 membership. It does not independently verify raw BGE scores, 5th-page cutoffs, BGE percentiles or the full top-10 order. Re-review fixes in `scripts/e_sens.py` (zero-variance guards, BGE sample independent of e5, e5 parity detail) left every reported number unchanged.

## 0. Checks against the main runs

- qwen max: 0 / 22383 hit rows differ from the main run
- ds max: 0 / 22383 hit rows differ from the main run
- qwen rrf: 0 / 7461 hit rows differ from the main run
- qwen e5 frozen measure: expected 1216 missed pages, dump 1216, matched 1216 (missing 0, extra 0); max |error| dsim_sub (vs dsim_sub) 1.19e-07, dsim_para (vs dsim_para) 5.96e-08, c_0 (vs sim_orig) 0.00e+00
- ds e5 frozen measure: expected 1286 missed pages, dump 1286, matched 1286 (missing 0, extra 0); max |error| dsim_sub (vs dsim_sub) 1.19e-07, dsim_para (vs dsim_para) 5.96e-08, c_0 (vs sim_orig) 0.00e+00
- qwen: fallback questions 40; P2m / P3 / P3s top-5 lists differing from P2: 0
- qwen: BGE diagnostic rank <= 5 vs retrieved top-5 membership: 0 / 9464 disagree
- ds: fallback questions 0; P2m / P3 / P3s top-5 lists differing from P2: 0
- ds: BGE diagnostic rank <= 5 vs retrieved top-5 membership: 0 / 9948 disagree

## 1. Evidence pages gained / lost relative to P2 (max fusion, K = 5; pp of evidence, 1/n_ev)

| arm | pipeline | stratum | questions | gained | lost | net (= hit diff) | pages swapped / question |
|---|---|---|---|---|---|---|---|
| Qwen | P2m | all | 927 | +3.3 [+2.4, +4.4] | +2.6 [+1.9, +3.4] | +0.7 [-0.5, +1.9] | 0.67 |
| Qwen | P2m | k = 1 | 127 | +2.2 [+0.3, +4.7] | +1.1 [+0.1, +2.5] | +1.1 [-1.4, +3.8] | 0.36 |
| Qwen | P2m | k >= 2 | 760 | +3.7 [+2.5, +4.9] | +3.0 [+2.1, +3.9] | +0.7 [-0.7, +2.1] | 0.76 |
| Qwen | P2m | MMLongBench-Doc | 136 | +0.8 [+0.0, +1.8] | +2.2 [+0.5, +4.8] | -1.3 [-4.3, +0.8] | 0.60 |
| Qwen | P2m | LongDocURL | 791 | +3.8 [+2.7, +5.0] | +2.7 [+2.0, +3.5] | +1.1 [-0.2, +2.4] | 0.69 |
| Qwen | P3 | all | 927 | +4.9 [+3.8, +6.0] | +2.8 [+2.0, +3.6] | +2.1 [+0.8, +3.4] | 0.84 |
| Qwen | P3 | k = 1 | 127 | +1.2 [+0.0, +3.1] | +0.7 [+0.0, +1.7] | +0.6 [-1.1, +2.6] | 0.41 |
| Qwen | P3 | k >= 2 | 760 | +5.8 [+4.5, +7.1] | +3.3 [+2.4, +4.3] | +2.5 [+0.9, +4.0] | 0.96 |
| Qwen | P3 | MMLongBench-Doc | 136 | +5.3 [+3.0, +7.7] | +3.2 [+1.5, +5.3] | +2.0 [-1.0, +5.1] | 1.10 |
| Qwen | P3 | LongDocURL | 791 | +4.8 [+3.7, +6.1] | +2.7 [+1.9, +3.6] | +2.1 [+0.7, +3.5] | 0.80 |
| DeepSeek | P2m | all | 927 | +2.3 [+1.6, +3.1] | +1.9 [+1.2, +2.7] | +0.4 [-0.5, +1.3] | 0.49 |
| DeepSeek | P2m | k = 1 | 473 | +2.4 [+1.4, +3.4] | +1.1 [+0.5, +2.0] | +1.2 [-0.1, +2.4] | 0.37 |
| DeepSeek | P2m | k >= 2 | 454 | +2.3 [+1.4, +3.4] | +2.7 [+1.6, +4.0] | -0.4 [-1.9, +1.0] | 0.61 |
| DeepSeek | P2m | MMLongBench-Doc | 136 | +1.6 [+0.4, +3.0] | +1.8 [+0.4, +3.5] | -0.1 [-2.5, +2.0] | 0.54 |
| DeepSeek | P2m | LongDocURL | 791 | +2.5 [+1.7, +3.3] | +1.9 [+1.2, +2.8] | +0.5 [-0.6, +1.5] | 0.48 |
| DeepSeek | P3 | all | 927 | +4.4 [+3.3, +5.5] | +2.8 [+2.0, +3.7] | +1.6 [+0.3, +2.9] | 0.75 |
| DeepSeek | P3 | k = 1 | 473 | +2.9 [+1.8, +4.3] | +1.4 [+0.8, +2.0] | +1.6 [+0.2, +3.1] | 0.54 |
| DeepSeek | P3 | k >= 2 | 454 | +5.9 [+4.4, +7.4] | +4.3 [+2.9, +6.0] | +1.6 [-0.5, +3.6] | 0.98 |
| DeepSeek | P3 | MMLongBench-Doc | 136 | +5.3 [+2.5, +8.5] | +3.2 [+0.9, +6.6] | +2.1 [-2.2, +6.1] | 0.97 |
| DeepSeek | P3 | LongDocURL | 791 | +4.2 [+3.1, +5.4] | +2.7 [+1.9, +3.6] | +1.5 [+0.2, +2.8] | 0.72 |

## 2. K x fusion (rep 0): hit rates and paired differences (pp)

| arm | fusion | K | P2 | P2m | P3 | P3s | P3 − P2 | P3 − P2m | P3s − P2 | M2 shared(P2m) − shared(P3) |
|---|---|---|---|---|---|---|---|---|---|---|
| Qwen | max | 3 | 43.6 | 44.6 | 44.8 | 43.5 | +1.2 [-0.1, +2.4] | +0.2 [-1.1, +1.4] | -0.1 [-2.1, +2.0] | +0.14 [+0.07, +0.20] |
| Qwen | max | 5 | 54.3 | 55.0 | 56.4 | 55.1 | +2.1 [+0.8, +3.4] | +1.4 [+0.1, +2.6] | +0.8 [-1.4, +3.0] | +0.17 [+0.10, +0.26] |
| Qwen | max | 10 | 67.2 | 69.4 | 69.6 | 68.3 | +2.4 [+1.2, +3.7] | +0.3 [-0.9, +1.5] | +1.1 [-0.7, +3.0] | +0.30 [+0.18, +0.43] |
| Qwen | rrf | 3 | 43.6 | 45.1 | 42.2 | 40.6 | -1.4 [-3.1, +0.4] | -2.9 [-4.8, -1.0] | -3.0 [-4.9, -0.9] | +0.40 [+0.33, +0.46] |
| Qwen | rrf | 5 | 54.3 | 55.4 | 52.4 | 51.7 | -1.8 [-3.6, -0.1] | -3.0 [-4.8, -1.2] | -2.6 [-4.8, -0.4] | +0.63 [+0.55, +0.71] |
| Qwen | rrf | 10 | 67.2 | 69.1 | 67.9 | 66.0 | +0.7 [-0.9, +2.2] | -1.2 [-2.7, +0.3] | -1.2 [-3.1, +0.8] | +0.89 [+0.79, +1.01] |
| DeepSeek | max | 3 | 43.6 | 44.1 | 44.7 | 44.2 | +1.2 [-0.1, +2.5] | +0.6 [-0.7, +1.9] | +0.7 [-1.4, +2.6] | +0.17 [+0.12, +0.22] |
| DeepSeek | max | 5 | 54.3 | 54.7 | 55.8 | 55.6 | +1.6 [+0.3, +2.9] | +1.1 [-0.1, +2.4] | +1.3 [-0.8, +3.3] | +0.26 [+0.20, +0.33] |
| DeepSeek | max | 10 | 67.2 | 68.0 | 69.8 | 69.6 | +2.6 [+1.4, +4.0] | +1.9 [+0.7, +3.0] | +2.4 [+0.6, +4.1] | +0.48 [+0.36, +0.60] |
| DeepSeek | rrf | 3 | 43.6 | 45.0 | 43.2 | 41.8 | -0.4 [-2.0, +1.2] | -1.8 [-3.2, -0.3] | -1.8 [-3.7, +0.2] | +0.26 [+0.21, +0.32] |
| DeepSeek | rrf | 5 | 54.3 | 55.7 | 53.1 | 53.2 | -1.1 [-2.6, +0.2] | -2.6 [-3.8, -1.3] | -1.1 [-3.3, +1.0] | +0.37 [+0.31, +0.43] |
| DeepSeek | rrf | 10 | 67.2 | 69.4 | 68.4 | 67.7 | +1.2 [-0.3, +2.7] | -1.0 [-2.4, +0.3] | +0.5 [-1.4, +2.5] | +0.55 [+0.47, +0.65] |

## 3. By number of sub-questions k (max, K = 5; k chosen by the generator, descriptive)

| arm | stratum | questions | P3 − P2 | P3 − P2m |
|---|---|---|---|---|
| Qwen | k = 1 | 127 | +0.6 [-1.1, +2.6] | -0.5 [-2.7, +1.5] |
| Qwen | k >= 2 | 760 | +2.5 [+0.9, +4.0] | +1.7 [+0.2, +3.3] |
| DeepSeek | k = 1 | 473 | +1.6 [+0.2, +3.1] | +0.3 [-0.8, +1.6] |
| DeepSeek | k >= 2 | 454 | +1.6 [-0.5, +3.6] | +2.0 [-0.1, +4.1] |

## 4. M2 (pages shared with P2: P2m − P3) by generation rep (max, K = 5)

| arm | rep 0 (T = 0) | rep 1 (T = 0.7) | rep 2 (T = 0.7) |
|---|---|---|---|
| Qwen | +0.17 [+0.10, +0.26] (n 887) | +0.20 [+0.12, +0.30] (n 884) | +0.19 [+0.10, +0.27] (n 874) |
| DeepSeek | +0.26 [+0.20, +0.33] (n 927) | +0.20 [+0.13, +0.27] (n 927) | +0.23 [+0.16, +0.30] (n 927) |

## 5. M1 sensitivity: recovery P3 − P2m on P2-missed evidence pages at equal closeness

Frozen M1 (D15): |dsim_sub − dsim_para| <= 0.2 on the mean-centred e5 measure, unweighted pages. Variants: bandwidth; SD-standardised centring (sz); mid-rank percentile among the question's non-evidence pages (pct); max including the original question (suffix 0); 1/n_ev weights; regression intercept (difference at zero closeness gap, all missed pages); BGE best-chunk percentile (retriever-native).

| arm | variant | pages | P3 rec % | P2m rec % | P3 − P2m (pp) |
|---|---|---|---|---|---|
| Qwen | frozen (c, τ 0.2) | 494 | 8.5 | 4.5 | +4.0 [+1.5, +6.9] |
| Qwen | c, τ 0.05 | 150 | 7.3 | 4.0 | +3.3 [+0.6, +7.0] |
| Qwen | c, τ 0.1 | 285 | 8.4 | 4.6 | +3.9 [+0.7, +7.5] |
| Qwen | c, τ 0.3 | 656 | 9.0 | 4.7 | +4.3 [+2.2, +6.5] |
| Qwen | c, τ 0.5 | 922 | 8.7 | 6.0 | +2.7 [+0.6, +4.9] |
| Qwen | frozen, weight 1/n_ev | 494 | 9.5 | 4.9 | +4.6 [+1.8, +7.5] |
| Qwen | sz (÷ SD), τ 0.1 | 259 | 8.1 | 3.9 | +4.2 [+0.7, +8.0] |
| Qwen | sz (÷ SD), τ 0.2 | 477 | 9.2 | 4.2 | +5.0 [+2.3, +8.0] |
| Qwen | pct, τ 0.01 | 225 | 14.7 | 8.0 | +6.7 [+1.9, +11.4] |
| Qwen | pct, τ 0.02 | 346 | 14.5 | 8.7 | +5.8 [+1.5, +10.0] |
| Qwen | pct, τ 0.05 | 585 | 11.8 | 6.8 | +5.0 [+2.1, +7.7] |
| Qwen | pct incl. q0, τ 0.02 | 427 | 11.7 | 7.3 | +4.4 [+1.4, +7.6] |
| Qwen | pct incl. q0, τ 0.05 | 664 | 10.8 | 7.2 | +3.6 [+1.0, +6.2] |
| Qwen | BGE pct, τ 0.01 | 336 | 6.5 | 6.2 | +0.3 [-1.0, +1.7] |
| Qwen | BGE pct, τ 0.02 | 456 | 6.6 | 7.0 | -0.4 [-2.1, +1.1] |
| Qwen | regression on c gap (intercept) | 1216 | | | +2.8 [+0.8, +4.8] |
| Qwen | regression on pct gap (intercept) | 1216 | | | +2.9 [+0.9, +5.0] |
| DeepSeek | frozen (c, τ 0.2) | 701 | 6.3 | 3.1 | +3.1 [+1.3, +5.1] |
| DeepSeek | c, τ 0.05 | 256 | 6.2 | 2.3 | +3.9 [+1.1, +7.2] |
| DeepSeek | c, τ 0.1 | 441 | 6.1 | 3.2 | +2.9 [+0.8, +5.3] |
| DeepSeek | c, τ 0.3 | 895 | 6.4 | 3.4 | +3.0 [+1.2, +5.1] |
| DeepSeek | c, τ 0.5 | 1103 | 6.8 | 3.5 | +3.3 [+1.5, +5.1] |
| DeepSeek | frozen, weight 1/n_ev | 701 | 7.9 | 3.9 | +4.0 [+1.7, +6.4] |
| DeepSeek | sz (÷ SD), τ 0.1 | 419 | 6.0 | 2.9 | +3.1 [+0.7, +5.6] |
| DeepSeek | sz (÷ SD), τ 0.2 | 681 | 6.3 | 2.6 | +3.7 [+1.8, +5.7] |
| DeepSeek | pct, τ 0.01 | 313 | 7.3 | 5.8 | +1.6 [-1.7, +5.0] |
| DeepSeek | pct, τ 0.02 | 480 | 7.7 | 6.5 | +1.2 [-1.5, +3.8] |
| DeepSeek | pct, τ 0.05 | 767 | 7.7 | 5.2 | +2.5 [+0.1, +4.9] |
| DeepSeek | pct incl. q0, τ 0.02 | 613 | 7.8 | 5.5 | +2.3 [-0.2, +4.7] |
| DeepSeek | pct incl. q0, τ 0.05 | 895 | 7.4 | 5.0 | +2.3 [+0.4, +4.4] |
| DeepSeek | BGE pct, τ 0.01 | 487 | 3.7 | 3.3 | +0.4 [+0.0, +1.1] |
| DeepSeek | BGE pct, τ 0.02 | 617 | 4.5 | 3.1 | +1.5 [+0.5, +2.7] |
| DeepSeek | regression on c gap (intercept) | 1286 | | | +3.1 [+1.3, +4.8] |
| DeepSeek | regression on pct gap (intercept) | 1286 | | | +3.2 [+1.4, +5.0] |

Paired closeness gap on the frozen M1 pages (does equal mean-centred closeness hide a rank advantage?):

- Qwen (494 frozen-M1 pages): pct_sub − pct_para = +0.48 [+0.06, +0.93] pct-points (n 494); sz_sub − sz_para = +0.010 [-0.005, +0.025] (n 494); BGE pct P3 − P2m = -0.79 [-1.79, +0.18] pct-points (n 494)
- DeepSeek (701 frozen-M1 pages): pct_sub − pct_para = +0.08 [-0.27, +0.45] pct-points (n 701); sz_sub − sz_para = +0.024 [+0.001, +0.058] (n 701); BGE pct P3 − P2m = -0.27 [-1.21, +0.57] pct-points (n 701)

BGE diagnosis on all non-fallback P2-missed pages (independent of the e5 measure; max fusion): target-page score vs 5th-page cutoff. Pages no chunk covers have no score; documents with < 5 ranked pages have no cutoff.

| arm | set | missed pages | with score | with cutoff | mean target score | mean 5th-page cutoff | recovered % (all) |
|---|---|---|---|---|---|---|---|
| Qwen | P2 | 1226 | 1226 | 1226 | 0.5118 | 0.5607 | 0.0 |
| Qwen | P2m | 1226 | 1226 | 1226 | 0.5297 | 0.5752 | 6.3 |
| Qwen | P3 | 1226 | 1226 | 1226 | 0.5333 | 0.5773 | 9.4 |
| Qwen | P3s | 1226 | 1226 | 1226 | 0.5216 | 0.5631 | 15.8 |
| Qwen | discordant | P3 only 84 / P2m only 46 | P3-only pages whose P3 score beats P2m's cutoff: 79% | P2m-only pages whose P2m score beats P3's cutoff: 80% | |
| DeepSeek | P2 | 1296 | 1296 | 1296 | 0.5125 | 0.5607 | 0.0 |
| DeepSeek | P2m | 1296 | 1296 | 1296 | 0.5226 | 0.5681 | 4.3 |
| DeepSeek | P3 | 1296 | 1296 | 1296 | 0.5290 | 0.5733 | 7.6 |
| DeepSeek | P3s | 1296 | 1296 | 1296 | 0.5159 | 0.5574 | 13.3 |
| DeepSeek | discordant | P3 only 71 / P2m only 28 | P3-only pages whose P3 score beats P2m's cutoff: 90% | P2m-only pages whose P2m score beats P3's cutoff: 89% | |

## 6. M4 (all non-fallback, defined P2-missed pages)

- Qwen: M4a r(X_e5, dsim_sub) = +0.114 [-0.038, +0.247]; r(X_gte, dsim_sub) = +0.080 [-0.091, +0.231]; M4b P3 recovery high − low X tercile = +0.8 [-5.2, +6.0] pp (438 / 379 pages)
- DeepSeek: M4a r(X_e5, dsim_sub) = +0.135 [+0.055, +0.206]; r(X_gte, dsim_sub) = +0.105 [+0.025, +0.173]; M4b P3 recovery high − low X tercile = -1.7 [-7.6, +2.9] pp (458 / 412 pages)

## 7. D15 family: bootstrap two-sided p and Holm adjustment (M1 frozen, M2, M3, M4a)

- Qwen: M1 p 0.0030 (Holm 0.0090); M2 +0.17 [+0.10, +0.26] p 0.0005 (Holm 0.0020); M3 +0.024 [-0.007, +0.057] p 0.1221 (Holm 0.2441); M4a p 0.1561 (Holm 0.2441)
- DeepSeek: M1 p 0.0005 (Holm 0.0020); M2 +0.26 [+0.20, +0.33] p 0.0005 (Holm 0.0020); M3 +0.018 [-0.019, +0.055] p 0.3242 (Holm 0.3242); M4a p 0.0020 (Holm 0.0040)

## 8. Dispersion slope by k stratum (max, K = 5; weighted linear fit of page-level hit difference on X, no covariates; effect = slope x (X85 − X15) = slope x 0.084; pp)

| arm | stratum | questions | P3 − P2 | P3 − P2m |
|---|---|---|---|---|
| Qwen | all | 927 | -0.4 [-2.9, +2.1] | -0.2 [-2.3, +2.1] |
| Qwen | k = 1 | 127 | +2.2 [-0.2, +6.6] | -0.4 [-2.0, +0.9] |
| Qwen | k >= 2 | 760 | -0.7 [-3.7, +2.2] | -0.1 [-2.8, +2.5] |
| DeepSeek | all | 927 | -1.1 [-3.4, +1.0] | -1.1 [-3.2, +1.0] |
| DeepSeek | k = 1 | 473 | -1.2 [-3.8, +1.3] | -2.6 [-5.5, -0.1] |
| DeepSeek | k >= 2 | 454 | -0.9 [-4.4, +2.4] | +0.7 [-2.6, +3.7] |
