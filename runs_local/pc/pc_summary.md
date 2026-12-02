# Positive control (theory.md v1): synthetic two-page questions, practice docs only

- 80 questions (40 near / 40 far), 46 docs; parse-failure fallbacks (question x rep): 4
- **Pre-registered test (rep 0):** weighted mean d = hit(P3) - hit(P2m) = -0.100, one-sided WCR-t p = 0.9938 (t = -2.47, B = 9999) -> **FAIL**

| subset | rep | pages | P2 | P2m | P3 | P3 - P2m |
|---|---|---|---|---|---|---|
| all | 0 | 160 | 0.713 | 0.725 | 0.625 | -0.100 |
| all | 1 | 160 | 0.713 | 0.713 | 0.619 | -0.094 |
| all | 2 | 160 | 0.713 | 0.713 | 0.594 | -0.119 |
| near | 0 | 80 | 0.800 | 0.812 | 0.787 | -0.025 |
| near | 1 | 80 | 0.800 | 0.800 | 0.762 | -0.038 |
| near | 2 | 80 | 0.800 | 0.800 | 0.775 | -0.025 |
| far | 0 | 80 | 0.625 | 0.637 | 0.463 | -0.175 |
| far | 1 | 80 | 0.625 | 0.625 | 0.475 | -0.150 |
| far | 2 | 80 | 0.625 | 0.625 | 0.412 | -0.213 |
