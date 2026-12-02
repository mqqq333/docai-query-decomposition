# Reviewer sensitivity analyses (exploratory) — 2026-12-02

Source: `../runs_local/sens/sens_dump_smoke.json`; 3 questions / 2 docs. Doc-cluster bootstrap B = 1999, seed 20261202; hit = share of evidence pages in the top K (1/n_ev weighting). Fallback questions (Qwen) keep P2m = P3 = P2, as in the main analysis.

## 0. Checks against the main runs

- qwen max: 0 / 54 hit rows differ from the main run
- ds max: 0 / 54 hit rows differ from the main run
- qwen rrf: 0 / 18 hit rows differ from the main run
- qwen e5 frozen measure: expected 1 missed pages, dump 1, matched 1 (missing 0, extra 0); max |error| dsim_sub 0.00e+00, dsim_para 1.49e-08
- ds e5 frozen measure: expected 1 missed pages, dump 1, matched 1 (missing 0, extra 0); max |error| dsim_sub 0.00e+00, dsim_para 7.45e-09
- qwen: fallback questions 0; P2m / P3 / P3s top-5 lists differing from P2: 0
- qwen: BGE diagnostic rank <= 5 vs retrieved top-5 membership: 0 / 24 disagree
- ds: fallback questions 0; P2m / P3 / P3s top-5 lists differing from P2: 0
- ds: BGE diagnostic rank <= 5 vs retrieved top-5 membership: 0 / 24 disagree

## 1. Evidence pages gained / lost relative to P2 (max fusion, K = 5; pp of evidence, 1/n_ev)

| arm | pipeline | stratum | questions | gained | lost | net (= hit diff) | pages swapped / question |
|---|---|---|---|---|---|---|---|
| Qwen | P2m | all | 3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 1.00 |
| Qwen | P2m | k = 1 | 0 | n/a | n/a | n/a | nan |
| Qwen | P2m | k >= 2 | 3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 1.00 |
| Qwen | P2m | MMLongBench-Doc | 3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 1.00 |
| Qwen | P2m | LongDocURL | 0 | n/a | n/a | n/a | nan |
| Qwen | P3 | all | 3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 1.33 |
| Qwen | P3 | k = 1 | 0 | n/a | n/a | n/a | nan |
| Qwen | P3 | k >= 2 | 3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 1.33 |
| Qwen | P3 | MMLongBench-Doc | 3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 1.33 |
| Qwen | P3 | LongDocURL | 0 | n/a | n/a | n/a | nan |
| DeepSeek | P2m | all | 3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.33 |
| DeepSeek | P2m | k = 1 | 1 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.00 |
| DeepSeek | P2m | k >= 2 | 2 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.50 |
| DeepSeek | P2m | MMLongBench-Doc | 3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.33 |
| DeepSeek | P2m | LongDocURL | 0 | n/a | n/a | n/a | nan |
| DeepSeek | P3 | all | 3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.33 |
| DeepSeek | P3 | k = 1 | 1 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.00 |
| DeepSeek | P3 | k >= 2 | 2 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.50 |
| DeepSeek | P3 | MMLongBench-Doc | 3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.33 |
| DeepSeek | P3 | LongDocURL | 0 | n/a | n/a | n/a | nan |

## 2. K x fusion (rep 0): hit rates and paired differences (pp)

| arm | fusion | K | P2 | P2m | P3 | P3s | P3 − P2 | P3 − P2m | P3s − P2 | M2 shared(P2m) − shared(P3) |
|---|---|---|---|---|---|---|---|---|---|---|
| Qwen | max | 3 | 66.7 | 66.7 | 66.7 | 66.7 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.00 [+0.00, +0.00] |
| Qwen | max | 5 | 83.3 | 83.3 | 83.3 | 83.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.33 [+0.00, +0.50] |
| Qwen | max | 10 | 83.3 | 83.3 | 83.3 | 83.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.33 [+0.00, +1.00] |
| Qwen | rrf | 3 | 66.7 | 83.3 | 83.3 | 83.3 | +16.7 [+0.0, +25.0] | +0.0 [+0.0, +0.0] | +16.7 [+0.0, +25.0] | +0.00 [+0.00, +0.00] |
| Qwen | rrf | 5 | 83.3 | 83.3 | 83.3 | 83.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.33 [+0.00, +1.00] |
| Qwen | rrf | 10 | 83.3 | 83.3 | 83.3 | 83.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.33 [+0.00, +1.00] |
| DeepSeek | max | 3 | 66.7 | 66.7 | 50.0 | 66.7 | -16.7 [-50.0, +0.0] | -16.7 [-50.0, +0.0] | +0.0 [-50.0, +25.0] | +0.00 [-0.50, +1.00] |
| DeepSeek | max | 5 | 83.3 | 83.3 | 83.3 | 83.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.00 [+0.00, +0.00] |
| DeepSeek | max | 10 | 83.3 | 83.3 | 83.3 | 83.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +1.00 [+0.50, +2.00] |
| DeepSeek | rrf | 3 | 66.7 | 66.7 | 66.7 | 83.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +16.7 [+0.0, +25.0] | +0.00 [+0.00, +0.00] |
| DeepSeek | rrf | 5 | 83.3 | 83.3 | 83.3 | 83.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.33 [+0.00, +0.50] |
| DeepSeek | rrf | 10 | 83.3 | 83.3 | 83.3 | 83.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +1.00 [+0.50, +2.00] |

## 3. By number of sub-questions k (max, K = 5; k chosen by the generator, descriptive)

| arm | stratum | questions | P3 − P2 | P3 − P2m |
|---|---|---|---|---|
| Qwen | k = 1 | 0 | n/a | n/a |
| Qwen | k >= 2 | 3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| DeepSeek | k = 1 | 1 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| DeepSeek | k >= 2 | 2 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |

## 4. M2 (pages shared with P2: P2m − P3) by generation rep (max, K = 5)

| arm | rep 0 (T = 0) | rep 1 (T = 0.7) | rep 2 (T = 0.7) |
|---|---|---|---|
| Qwen | +0.33 [+0.00, +0.50] (n 3) | +0.00 [+0.00, +0.00] (n 3) | +0.00 [+0.00, +0.00] (n 3) |
| DeepSeek | +0.00 [+0.00, +0.00] (n 3) | -0.33 [-1.00, +0.00] (n 3) | +0.33 [+0.00, +0.50] (n 3) |

## 5. M1 sensitivity: recovery P3 − P2m on P2-missed evidence pages at equal closeness

Frozen M1 (D15): |dsim_sub − dsim_para| <= 0.2 on the mean-centred e5 measure, unweighted pages. Variants: bandwidth; SD-standardised centring (sz); mid-rank percentile among the question's non-evidence pages (pct); max including the original question (suffix 0); 1/n_ev weights; regression intercept (difference at zero closeness gap, all missed pages); BGE best-chunk percentile (retriever-native).

| arm | variant | pages | P3 rec % | P2m rec % | P3 − P2m (pp) |
|---|---|---|---|---|---|
| Qwen | frozen (c, τ 0.2) | 0 | | | — |
| Qwen | c, τ 0.05 | 0 | | | — |
| Qwen | c, τ 0.1 | 0 | | | — |
| Qwen | c, τ 0.3 | 0 | | | — |
| Qwen | c, τ 0.5 | 0 | | | — |
| Qwen | frozen, weight 1/n_ev | 0 | | | — |
| Qwen | sz (÷ SD), τ 0.1 | 0 | | | — |
| Qwen | sz (÷ SD), τ 0.2 | 0 | | | — |
| Qwen | pct, τ 0.01 | 0 | | | — |
| Qwen | pct, τ 0.02 | 0 | | | — |
| Qwen | pct, τ 0.05 | 0 | | | — |
| Qwen | pct incl. q0, τ 0.02 | 0 | | | — |
| Qwen | pct incl. q0, τ 0.05 | 0 | | | — |
| Qwen | BGE pct, τ 0.01 | 1 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] |
| Qwen | BGE pct, τ 0.02 | 1 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] |
| Qwen | regression on c gap (intercept) | 1 | | | n/a |
| Qwen | regression on pct gap (intercept) | 1 | | | n/a |
| DeepSeek | frozen (c, τ 0.2) | 1 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] |
| DeepSeek | c, τ 0.05 | 0 | | | — |
| DeepSeek | c, τ 0.1 | 0 | | | — |
| DeepSeek | c, τ 0.3 | 1 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] |
| DeepSeek | c, τ 0.5 | 1 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] |
| DeepSeek | frozen, weight 1/n_ev | 1 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] |
| DeepSeek | sz (÷ SD), τ 0.1 | 0 | | | — |
| DeepSeek | sz (÷ SD), τ 0.2 | 1 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] |
| DeepSeek | pct, τ 0.01 | 0 | | | — |
| DeepSeek | pct, τ 0.02 | 0 | | | — |
| DeepSeek | pct, τ 0.05 | 0 | | | — |
| DeepSeek | pct incl. q0, τ 0.02 | 1 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] |
| DeepSeek | pct incl. q0, τ 0.05 | 1 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] |
| DeepSeek | BGE pct, τ 0.01 | 0 | | | — |
| DeepSeek | BGE pct, τ 0.02 | 0 | | | — |
| DeepSeek | regression on c gap (intercept) | 1 | | | n/a |
| DeepSeek | regression on pct gap (intercept) | 1 | | | n/a |

Paired closeness gap on the frozen M1 pages (does equal mean-centred closeness hide a rank advantage?):

- Qwen (0 frozen-M1 pages): pct_sub − pct_para = n/a (n 0); sz_sub − sz_para = n/a (n 0); BGE pct P3 − P2m = n/a (n 0)
- DeepSeek (1 frozen-M1 pages): pct_sub − pct_para = +5.88 [+5.88, +5.88] pct-points (n 1); sz_sub − sz_para = +0.150 [+0.150, +0.150] (n 1); BGE pct P3 − P2m = -9.43 [-9.43, -9.43] pct-points (n 1)

BGE diagnosis on all non-fallback P2-missed pages (independent of the e5 measure; max fusion): target-page score vs 5th-page cutoff. Pages no chunk covers have no score; documents with < 5 ranked pages have no cutoff.

| arm | set | missed pages | with score | with cutoff | mean target score | mean 5th-page cutoff | recovered % (all) |
|---|---|---|---|---|---|---|---|
| Qwen | P2 | 1 | 1 | 1 | 0.4847 | 0.5487 | 0.0 |
| Qwen | P2m | 1 | 1 | 1 | 0.5227 | 0.5703 | 0.0 |
| Qwen | P3 | 1 | 1 | 1 | 0.5318 | 0.5906 | 0.0 |
| Qwen | P3s | 1 | 1 | 1 | 0.5318 | 0.5906 | 0.0 |
| Qwen | discordant | P3 only 0 / P2m only 0 | P3-only pages whose P3 score beats P2m's cutoff: nan% | P2m-only pages whose P2m score beats P3's cutoff: nan% | |
| DeepSeek | P2 | 1 | 1 | 1 | 0.4847 | 0.5487 | 0.0 |
| DeepSeek | P2m | 1 | 1 | 1 | 0.4935 | 0.5503 | 0.0 |
| DeepSeek | P3 | 1 | 1 | 1 | 0.5018 | 0.5721 | 0.0 |
| DeepSeek | P3s | 1 | 1 | 1 | 0.5018 | 0.5721 | 0.0 |
| DeepSeek | discordant | P3 only 0 / P2m only 0 | P3-only pages whose P3 score beats P2m's cutoff: nan% | P2m-only pages whose P2m score beats P3's cutoff: nan% | |

## 6. M4 (all non-fallback, defined P2-missed pages)

- Qwen: M4a r(X_e5, dsim_sub) = n/a; r(X_gte, dsim_sub) = n/a; M4b P3 recovery high − low X tercile = n/a pp (1 / 0 pages)
- DeepSeek: M4a r(X_e5, dsim_sub) = n/a; r(X_gte, dsim_sub) = n/a; M4b P3 recovery high − low X tercile = n/a pp (1 / 0 pages)

## 7. D15 family: bootstrap two-sided p and Holm adjustment (M1 frozen, M2, M3, M4a)

- Qwen: M1 p nan (Holm nan); M2 +0.33 [+0.00, +0.50] p 0.5123 (Holm 1.0000); M3 +0.000 [+0.000, +0.000] p 1.0000 (Holm 1.0000); M4a p nan (Holm nan)
- DeepSeek: M1 p 1.0000 (Holm 1.0000); M2 +0.00 [+0.00, +0.00] p 1.0000 (Holm 1.0000); M3 +0.000 [+0.000, +0.000] p 1.0000 (Holm 1.0000); M4a p nan (Holm nan)

## 8. Dispersion slope by k stratum (max, K = 5; weighted linear fit of page-level hit difference on X, no covariates; effect = slope x (X85 − X15) = slope x 0.084; pp)

| arm | stratum | questions | P3 − P2 | P3 − P2m |
|---|---|---|---|---|
| Qwen | all | 3 | n/a | n/a |
| Qwen | k = 1 | 0 | n/a | n/a |
| Qwen | k >= 2 | 3 | n/a | n/a |
| DeepSeek | all | 3 | n/a | n/a |
| DeepSeek | k = 1 | 1 | n/a | n/a |
| DeepSeek | k >= 2 | 2 | n/a | n/a |
