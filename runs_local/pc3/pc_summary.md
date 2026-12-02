# Positive control (theory.md v1): synthetic two-page questions, practice docs only; multi-query fusion: max

- 80 questions (40 near / 40 far), 52 docs; parse-failure fallbacks (question x rep): 7
- **Pre-registered test (rep 0):** weighted mean d = hit(P3) - hit(P2m) = +0.037, one-sided WCR-t p = 0.0892 (t = 1.65, B = 9999) -> **FAIL**

| subset | rep | pages | P2 | P2m | P3 | P3 - P2m |
|---|---|---|---|---|---|---|
| all | 0 | 160 | 0.662 | 0.681 | 0.719 | +0.037 |
| all | 1 | 160 | 0.662 | 0.688 | 0.700 | +0.012 |
| all | 2 | 160 | 0.662 | 0.675 | 0.719 | +0.044 |
| near | 0 | 80 | 0.762 | 0.762 | 0.787 | +0.025 |
| near | 1 | 80 | 0.762 | 0.775 | 0.775 | +0.000 |
| near | 2 | 80 | 0.762 | 0.762 | 0.787 | +0.025 |
| far | 0 | 80 | 0.562 | 0.600 | 0.650 | +0.050 |
| far | 1 | 80 | 0.562 | 0.600 | 0.625 | +0.025 |
| far | 2 | 80 | 0.562 | 0.588 | 0.650 | +0.062 |
