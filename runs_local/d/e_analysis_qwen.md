# Exploratory analyses E1-E5 (theory.md; descriptive: the positive control failed, D12; P2m / P3 max fusion, D11)

Reader-page check: 0 of 4635 (question, pipeline) page lists disagree with the conf_max hits.

## E3 (P2 vs P1) and E4 (B25 vs P2): evidence-page hit, rep 0

| dataset | P1 | P2 | P2m | P3 | B25 |
|---|---|---|---|---|---|
| MMLongBench-Doc | 0.503 | 0.536 | 0.523 | 0.557 | 0.465 |
| LongDocURL | 0.498 | 0.544 | 0.555 | 0.565 | 0.501 |

Slope of d on X (weighted LPM and WCR-t as in H1; effect = beta x (X85 - X15) in pp; descriptive):

| comparison | subset | n_q | effect (pp) | two-sided p |
|---|---|---|---|---|
| E3: P2 - P1 | pooled | 927 | +2.7 | 0.2804 |
| E3: P2 - P1 | MMLongBench-Doc | 136 | -5.7 | 0.3350 |
| E3: P2 - P1 | LongDocURL | 791 | +3.8 | 0.1958 |
| E4: B25 - P2 | pooled | 927 | -3.0 | 0.2562 |
| E4: B25 - P2 | MMLongBench-Doc | 136 | +10.8 | 0.0916 |
| E4: B25 - P2 | LongDocURL | 791 | -4.3 | 0.1340 |

E4 MMLongBench-Doc: evidence pages hit only by BM25 0.134, only by bge-m3 (P2) 0.184, by both 0.302.

E4 LongDocURL: evidence pages hit only by BM25 0.104, only by bge-m3 (P2) 0.141, by both 0.337.

## E2: answer accuracy (official scorers, Qwen3.5-9B extraction) vs page hit

| dataset | pipeline | page hit | Acc | n |
|---|---|---|---|---|
| MMLongBench-Doc | P1 | 0.503 | 0.308 | 136 |
| MMLongBench-Doc | P2 | 0.536 | 0.322 | 136 |
| MMLongBench-Doc | P2m | 0.523 | 0.322 | 136 |
| MMLongBench-Doc | P3 | 0.557 | 0.367 | 136 |
| MMLongBench-Doc | B25 | 0.465 | 0.292 | 136 |
| LongDocURL | P1 | 0.498 | 0.483 | 791 |
| LongDocURL | P2 | 0.544 | 0.517 | 791 |
| LongDocURL | P2m | 0.555 | 0.535 | 791 |
| LongDocURL | P3 | 0.565 | 0.519 | 791 |
| LongDocURL | B25 | 0.501 | 0.481 | 791 |

MMLongBench-Doc: ranking by page hit P3 > P2 > P2m > P1 > B25; by Acc P3 > P2m > P2 > P1 > B25.

LongDocURL: ranking by page hit P3 > P2m > P2 > B25 > P1; by Acc P2m > P3 > P2 > P1 > B25.

- P3 vs P2: questions where page hit and answer score move in opposite directions: 9 / 927
- P3 vs P2m: questions where page hit and answer score move in opposite directions: 18 / 927
- P2 vs P1: questions where page hit and answer score move in opposite directions: 16 / 927
- B25 vs P2: questions where page hit and answer score move in opposite directions: 30 / 927

## E1: unanswerable MMLongBench-Doc questions on the confirmatory documents

| pipeline | n | correct refusal rate (95% doc bootstrap) |
|---|---|---|
| P1 | 95 | 0.821 [0.738, 0.898] |
| P2 | 95 | 0.853 [0.778, 0.922] |
| P2m | 95 | 0.853 [0.777, 0.918] |
| P3 | 95 | 0.821 [0.742, 0.901] |
| B25 | 95 | 0.863 [0.798, 0.928] |
- refusal P3 - P2: -3.2 [-9.5, +2.8] pp
- refusal P2m - P2: +0.0 [-3.1, +2.9] pp
- refusal P3 - P2m: -3.2 [-9.3, +2.5] pp
