# Positive control (theory.md v1): synthetic two-page questions, practice docs only; multi-query fusion: max

- 80 questions (40 near / 40 far), 52 docs; parse-failure fallbacks (question x rep): 0
- **Pre-registered test (rep 0):** weighted mean d = hit(P3) - hit(P2m) = +0.037, one-sided WCR-t p = 0.0291 (t = 2.01, B = 9999) -> **PASS**

| subset | rep | pages | P2 | P2m | P3 | P3 - P2m |
|---|---|---|---|---|---|---|
| all | 0 | 160 | 0.662 | 0.669 | 0.706 | +0.038 |
| all | 1 | 160 | 0.662 | 0.662 | 0.713 | +0.050 |
| all | 2 | 160 | 0.662 | 0.656 | 0.700 | +0.044 |
| near | 0 | 80 | 0.762 | 0.762 | 0.775 | +0.013 |
| near | 1 | 80 | 0.762 | 0.750 | 0.787 | +0.037 |
| near | 2 | 80 | 0.762 | 0.750 | 0.750 | +0.000 |
| far | 0 | 80 | 0.562 | 0.575 | 0.637 | +0.062 |
| far | 1 | 80 | 0.562 | 0.575 | 0.637 | +0.062 |
| far | 2 | 80 | 0.562 | 0.562 | 0.650 | +0.088 |
