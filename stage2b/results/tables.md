# Stage 2b results

Runs with errors: 0.

## Decision (gap = SGBGC-keep − SGBGC, mean over 5 and 20 labels/class and both sizes)

| Dataset | seeds | Gap | 95% CI | Full graph, 20/class | Majority guess | Informative? | H1 |
|---|---|---|---|---|---|---|---|
| Amazon-Photo | 10 | -5.97 | ±2.10 | 91.1 | 25.4 | yes | refuted |
| Amazon-Computers | 10 | -19.38 | ±8.20 | 83.3 | 37.4 | yes | refuted |
| WikiCS | 10 | -17.32 | ±3.00 | 74.6 | 23.0 | yes | refuted |
| Roman-empire | 10 | -13.91 | ±1.13 | 27.0 | 14.6 | yes | refuted |
| Amazon-ratings | 10 | +1.36 | ±1.95 | 27.3 | 36.0 | no | unclear |

Informative datasets: 4; supported 0, refuted 4. **Overall: DOES NOT GENERALISE**

## Accuracy per setting (test %, mean ± sd over seeds)

| Dataset | Labels | Keep | Full graph | SGBGC | SGBGC-keep | Gap | SGBGC nodes kept | Super-nodes (SGBGC / keep) |
|---|---|---|---|---|---|---|---|---|
| Amazon-Photo | 5 / class | 30% | 87.8 | 74.4 ± 3.7 | 80.0 ± 5.0 | +5.5 | 40 | 40 / 2381 |
| Amazon-Photo | 5 / class | 10% | 87.8 | 74.4 ± 3.7 | 64.0 ± 6.8 | -10.4 | 40 | 40 / 883 |
| Amazon-Photo | 20 / class | 30% | 91.1 | 89.0 ± 1.9 | 85.8 ± 3.2 | -3.3 | 159 | 159 / 2381 |
| Amazon-Photo | 20 / class | 10% | 91.1 | 89.0 ± 1.9 | 73.2 ± 6.5 | -15.8 | 159 | 159 / 883 |
| Amazon-Photo | 10% | 30% | 92.6 | 91.9 ± 1.2 | 87.3 ± 3.1 | -4.6 | 752 | 752 / 2381 |
| Amazon-Photo | 10% | 10% | 92.6 | 91.9 ± 1.2 | 87.2 ± 3.9 | -4.7 | 752 | 752 / 883 |
| Amazon-Photo | whole pool | 30% | 93.4 | 90.0 ± 2.5 | 90.5 ± 1.5 | +0.5 | 7094 | 2295 / 2381 |
| Amazon-Photo | whole pool | 10% | 93.4 | 87.5 ± 1.8 | 87.8 ± 1.6 | +0.3 | 7424 | 765 / 883 |
| Amazon-Computers | 5 / class | 30% | 77.0 | 57.6 ± 14.7 | 53.2 ± 9.5 | -4.4 | 49 | 49 / 4327 |
| Amazon-Computers | 5 / class | 10% | 77.0 | 57.6 ± 14.7 | 38.2 ± 8.5 | -19.4 | 49 | 49 / 1651 |
| Amazon-Computers | 20 / class | 30% | 83.3 | 79.8 ± 3.1 | 60.6 ± 5.0 | -19.1 | 195 | 195 / 4327 |
| Amazon-Computers | 20 / class | 10% | 83.3 | 79.8 ± 3.1 | 45.3 ± 9.3 | -34.5 | 195 | 195 / 1651 |
| Amazon-Computers | 10% | 30% | 88.3 | 84.2 ± 0.2 | 80.4 ± 3.8 | -3.8 | 1346 | 1346 / 4327 |
| Amazon-Computers | 10% | 10% | 88.3 | 84.2 ± 0.2 | 72.4 ± 10.3 | -11.8 | 1346 | 1346 / 1651 |
| Amazon-Computers | whole pool | 30% | 89.9 | 86.7 ± 1.0 | 87.6 ± 1.3 | +0.9 | 13102 | 4125 / 4327 |
| Amazon-Computers | whole pool | 10% | 89.9 | 78.5 ± 2.0 | 77.9 ± 0.9 | -0.6 | 13374 | 1375 / 1651 |
| WikiCS | 5 / class | 30% | 67.7 | 67.8 ± 4.8 | 54.3 ± 4.2 | -13.4 | 48 | 48 / 3752 |
| WikiCS | 5 / class | 10% | 67.7 | 67.8 ± 4.8 | 46.2 ± 9.3 | -21.6 | 48 | 48 / 1486 |
| WikiCS | 20 / class | 30% | 74.6 | 75.7 ± 1.7 | 63.8 ± 4.1 | -11.9 | 192 | 192 / 3752 |
| WikiCS | 20 / class | 10% | 74.6 | 75.7 ± 1.7 | 53.4 ± 5.7 | -22.3 | 192 | 192 / 1486 |
| WikiCS | 10% | 30% | 78.9 | 77.9 ± 1.3 | 73.9 ± 0.7 | -4.1 | 1136 | 1136 / 3752 |
| WikiCS | 10% | 10% | 78.9 | 77.9 ± 1.3 | 67.5 ± 1.8 | -10.5 | 1136 | 1136 / 1486 |
| WikiCS | whole pool | 30% | 79.6 | 76.3 ± 2.0 | 77.3 ± 1.7 | +1.0 | 10910 | 3510 / 3752 |
| WikiCS | whole pool | 10% | 79.6 | 72.9 ± 1.4 | 75.8 ± 2.0 | +2.9 | 11230 | 1170 / 1486 |
| Roman-empire | 5 / class | 30% | 19.0 | 24.9 ± 3.0 | 11.8 ± 1.5 | -13.1 | 90 | 90 / 6798 |
| Roman-empire | 5 / class | 10% | 19.0 | 24.9 ± 3.0 | 9.3 ± 1.7 | -15.7 | 90 | 90 / 2266 |
| Roman-empire | 20 / class | 30% | 27.0 | 29.2 ± 1.5 | 17.4 ± 1.6 | -11.8 | 360 | 360 / 6798 |
| Roman-empire | 20 / class | 10% | 27.0 | 29.2 ± 1.5 | 14.2 ± 1.1 | -15.0 | 360 | 360 / 2266 |
| Roman-empire | 10% | 30% | 42.1 | 30.2 ± 1.6 | 34.5 ± 2.0 | +4.3 | 2266 | 2266 / 6798 |
| Roman-empire | 10% | 10% | 42.1 | 30.0 ± 2.4 | 26.9 ± 0.9 | -3.1 | 2444 | 2266 / 2266 |
| Roman-empire | whole pool | 30% | 46.3 | 32.0 ± 2.3 | 32.4 ± 1.7 | +0.4 | 22601 | 6798 / 6798 |
| Roman-empire | whole pool | 10% | 46.3 | 25.1 ± 2.1 | 24.4 ± 1.3 | -0.6 | 22653 | 2266 / 2266 |
| Amazon-ratings | 5 / class | 30% | 24.9 | 24.5 ± 2.3 | 24.6 ± 3.0 | +0.2 | 25 | 25 / 7347 |
| Amazon-ratings | 5 / class | 10% | 24.9 | 24.5 ± 2.3 | 24.7 ± 3.7 | +0.2 | 25 | 25 / 2449 |
| Amazon-ratings | 20 / class | 30% | 27.3 | 25.3 ± 2.9 | 27.5 ± 3.9 | +2.3 | 100 | 100 / 7347 |
| Amazon-ratings | 20 / class | 10% | 27.3 | 25.3 ± 2.9 | 28.0 ± 4.2 | +2.8 | 100 | 100 / 2449 |
| Amazon-ratings | 10% | 30% | 40.6 | 40.1 ± 1.9 | 40.4 ± 1.6 | +0.3 | 2449 | 2449 / 7347 |
| Amazon-ratings | 10% | 10% | 40.6 | 38.8 ± 3.0 | 38.5 ± 1.7 | -0.3 | 2477 | 2449 / 2449 |
| Amazon-ratings | whole pool | 30% | 41.3 | 39.2 ± 1.2 | 39.2 ± 1.7 | +0.1 | 24214 | 7347 / 7347 |
| Amazon-ratings | whole pool | 10% | 41.3 | 38.2 ± 0.8 | 38.3 ± 0.3 | +0.0 | 24409 | 2449 / 2449 |

Trend budgets (10%, whole pool) use 3 seeds (Amendment 1); the decision uses only 5 and 20 per class.
