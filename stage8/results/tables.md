# Stage 8 results

Main runs: 2670; errors: 0.

## Decision (gain = LAC − K0, mean over 5 and 20 labels/class and GCN + SAGE)

| Dataset | seeds | Gain | 95% CI | Full graph best (20/class) | Majority | Informative |
|---|---|---|---|---|---|---|
| Cora | 10 | +0.80 | ±2.10 | 79.8 | 31.3 | yes |
| Citeseer | 10 | +0.96 | ±2.01 | 67.2 | 20.7 | yes |
| PubMed | 10 | +1.20 | ±2.52 | 78.2 | 41.2 | yes |
| Coauthor-CS | 10 | +2.51 | ±1.06 | 90.7 | 22.5 | yes |
| Amazon-Photo | 10 | +8.81 | ±2.41 | 90.7 | 25.2 | yes |
| Amazon-Computers | 10 | +16.03 | ±4.33 | 82.8 | 38.5 | yes |
| WikiCS | 10 | +8.55 | ±1.76 | 74.4 | 23.1 | yes |
| Roman-empire | 10 | +10.13 | ±1.02 | 54.2 | 14.8 | yes |
| Amazon-ratings | 10 | -2.33 | ±1.99 | 27.3 | 36.8 | no |

Informative: 8. CI > 0: 5 (need ≥ 6). CI below −2: 0. Mean ≤ 0: 0. Median coarsening time LAC/K0: 1.20 (need ≤ 2). Median peak memory: LAC 0 MB vs K0 0 MB.

**Outcome: INCONCLUSIVE**

## Accuracy (test %, mean over 10 seeds)

| Dataset | Labels/class | full GCN | full SAGE | K0 GCN | K0 SAGE | LAC GCN | LAC SAGE | K2 GCN | loukas GCN | sgbgc GCN | CGC GCN |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Cora | 1 | 48.1 | 45.8 | 66.5 | 57.2 | 62.0 | 55.2 | 59.3 | 43.0 | 38.9 | 50.0 |
| Cora | 5 | 72.5 | 68.5 | 72.1 | 67.0 | 74.7 | 69.2 | 74.8 | 55.6 | 60.3 | 72.3 |
| Cora | 20 | 79.8 | 78.6 | 78.4 | 75.7 | 78.7 | 73.8 | 80.3 | 68.9 | 76.1 | 79.8 |
| Citeseer | 1 | 42.6 | 40.1 | 53.2 | 49.5 | 54.9 | 50.5 | 47.5 | 45.4 | 36.7 | 41.1 |
| Citeseer | 5 | 59.9 | 57.4 | 61.6 | 57.8 | 60.8 | 59.3 | 61.2 | 54.3 | 54.0 | 60.8 |
| Citeseer | 20 | 67.2 | 66.9 | 66.6 | 65.1 | 68.7 | 66.1 | 65.6 | 62.9 | 65.7 | 67.5 |
| PubMed | 1 | 58.4 | 58.1 | 60.6 | 61.3 | 60.6 | 60.5 | 62.1 | 61.9 | 52.4 | 60.6 |
| PubMed | 5 | 70.4 | 67.0 | 68.7 | 66.8 | 68.7 | 68.3 | 70.1 | 66.5 | 65.1 | 69.1 |
| PubMed | 20 | 78.2 | 75.8 | 75.7 | 73.9 | 77.3 | 75.6 | 78.4 | 72.8 | 76.2 | 77.2 |
| Coauthor-CS | 1 | 72.3 | 74.1 | 78.1 | 74.6 | 79.4 | 80.0 | 75.5 | 35.4 | 62.2 | 73.2 |
| Coauthor-CS | 5 | 88.5 | 87.8 | 84.7 | 84.1 | 87.7 | 88.3 | 84.1 | 51.2 | 85.0 | 88.2 |
| Coauthor-CS | 20 | 90.7 | 90.3 | 88.4 | 88.1 | 89.7 | 89.7 | 88.8 | 68.9 | 90.7 | 90.8 |
| Amazon-Photo | 1 | 62.1 | 40.5 | 62.5 | 39.8 | 68.1 | 44.5 | 64.3 | 46.5 | 32.1 | 53.5 |
| Amazon-Photo | 5 | 85.3 | 80.4 | 81.4 | 63.8 | 83.0 | 82.4 | 82.1 | 56.2 | 70.9 | 69.6 |
| Amazon-Photo | 20 | 90.7 | 90.4 | 86.0 | 75.0 | 88.5 | 87.5 | 86.7 | 66.3 | 89.0 | 79.5 |
| Amazon-Computers | 1 | 59.1 | 36.0 | 57.8 | 23.8 | 61.9 | 34.6 | 54.9 | 39.5 | 22.9 | 35.5 |
| Amazon-Computers | 5 | 76.9 | 70.0 | 68.2 | 33.9 | 69.4 | 67.7 | 74.5 | 48.3 | 56.2 | 51.4 |
| Amazon-Computers | 20 | 82.8 | 79.1 | 72.1 | 51.2 | 75.8 | 76.6 | 75.5 | 54.1 | 80.3 | 57.3 |
| WikiCS | 1 | 45.0 | 45.0 | 46.1 | 38.4 | 51.1 | 46.3 | 49.6 | 21.1 | 35.4 | – |
| WikiCS | 5 | 67.3 | 66.5 | 58.9 | 52.3 | 64.8 | 63.1 | 62.2 | 33.7 | 67.6 | – |
| WikiCS | 20 | 74.4 | 74.3 | 65.0 | 57.2 | 70.4 | 69.4 | 68.7 | 35.7 | 74.8 | – |
| Roman-empire | 1 | 13.3 | 23.6 | 11.1 | 17.3 | 14.5 | 23.0 | 8.1 | 8.0 | 18.7 | 13.3 |
| Roman-empire | 5 | 20.5 | 38.6 | 15.7 | 24.9 | 21.6 | 38.4 | 12.2 | 8.4 | 25.8 | 20.0 |
| Roman-empire | 20 | 26.6 | 54.2 | 20.7 | 33.5 | 27.2 | 48.2 | 12.3 | 10.7 | 29.2 | 25.2 |
| Amazon-ratings | 1 | 26.9 | 25.7 | 25.0 | 24.5 | 26.1 | 23.4 | 23.6 | 24.9 | 25.7 | 30.6 |
| Amazon-ratings | 5 | 28.1 | 25.6 | 23.5 | 25.9 | 25.5 | 23.3 | 27.2 | 26.9 | 25.3 | 24.4 |
| Amazon-ratings | 20 | 27.3 | 24.8 | 28.8 | 28.0 | 25.2 | 22.8 | 28.8 | 30.4 | 25.1 | 25.1 |

## LAC vs other methods (GCN, paired gain, mean of 5 and 20 labels/class)

| Dataset | vs K0 | vs Loukas | vs SGBGC | vs K2 | vs full graph | 1 label/class: vs K0 (GCN+SAGE) |
|---|---|---|---|---|---|---|
| Cora | +1.5 ± 2.5 | +14.5 ± 4.5 | +8.5 ± 2.3 | -0.8 ± 1.6 | +0.6 ± 1.4 | -3.3 ± 6.4 |
| Citeseer | +0.7 ± 2.6 | +6.2 ± 2.8 | +4.9 ± 2.2 | +1.3 ± 2.7 | +1.2 ± 1.9 | +1.4 ± 6.4 |
| PubMed | +0.8 ± 2.7 | +3.4 ± 2.9 | +2.3 ± 1.9 | -1.2 ± 2.5 | -1.3 ± 1.4 | -0.4 ± 2.5 |
| Coauthor-CS | +2.1 ± 1.4 | +28.7 ± 4.2 | +0.8 ± 0.8 | +2.2 ± 1.3 | -0.9 ± 0.7 | +3.4 ± 2.9 |
| Amazon-Photo | +2.1 ± 1.7 | +24.5 ± 3.5 | +5.8 ± 4.1 | +1.3 ± 1.4 | -2.2 ± 1.4 | +5.2 ± 5.1 |
| Amazon-Computers | +2.5 ± 2.4 | +21.4 ± 4.3 | +4.4 ± 2.8 | -2.4 ± 2.6 | -7.2 ± 1.3 | +7.5 ± 5.2 |
| WikiCS | +5.6 ± 2.4 | +32.9 ± 2.9 | -3.6 ± 1.1 | +2.2 ± 2.0 | -3.3 ± 1.4 | +6.5 ± 4.9 |
| Roman-empire | +6.2 ± 0.7 | +14.8 ± 1.9 | -3.1 ± 1.1 | +12.1 ± 1.8 | +0.8 ± 0.9 | +4.6 ± 1.8 |
| Amazon-ratings | -0.8 ± 3.5 | -3.3 ± 4.0 | +0.1 ± 1.7 | -2.7 ± 3.1 | -2.4 ± 3.4 | +0.1 ± 3.8 |

## Cost (median over runs): coarsening seconds · peak extra MB

K0: first run per seed only (full from-scratch cost; Amendment 1). K2 shares K0's embedding, so its cost is not shown.

| Dataset | LAC | K0 | Loukas | SGBGC | CGC |
|---|---|---|---|---|---|
| Cora | 0.18 s · 0 MB | 0.44 s · 0 MB | 1.15 s · 0 MB | 0.29 s · 0 MB | 0.07 s · 0 MB |
| Citeseer | 0.30 s · 0 MB | 1.15 s · 188 MB | 1.09 s · 0 MB | 0.18 s · 0 MB | 0.15 s · 0 MB |
| PubMed | 4.03 s · 0 MB | 2.10 s · 0 MB | 10.55 s · 0 MB | 2.56 s · 7 MB | 0.17 s · 0 MB |
| Coauthor-CS | 5.32 s · 952 MB | 15.13 s · 2856 MB | 13.27 s · 952 MB | 8.97 s · 949 MB | 3.61 s · 1901 MB |
| Amazon-Photo | 0.97 s · 116 MB | 0.69 s · 0 MB | 8.94 s · 0 MB | 10.23 s · 8 MB | 0.21 s · 0 MB |
| Amazon-Computers | 2.20 s · 480 MB | 1.84 s · 80 MB | 24.07 s · 69 MB | 49.64 s · 48 MB | 0.41 s · 0 MB |
| WikiCS | 1.54 s · 211 MB | 1.02 s · 0 MB | 20.77 s · 84 MB | 33.24 s · 27 MB | – |
| Roman-empire | 4.05 s · 0 MB | 2.31 s · 0 MB | 12.74 s · 0 MB | 4.67 s · 0 MB | 0.12 s · 0 MB |
| Amazon-ratings | 5.85 s · 0 MB | 2.92 s · 0 MB | 13.59 s · 0 MB | 4.12 s · 0 MB | 0.20 s · 0 MB |

## Noise robustness (20 labels/class; drop = clean − noisy, mean over GCN and SAGE)

| Dataset | Noise | Full drop | K0 drop | LAC drop | LAC drop − K0 drop |
|---|---|---|---|---|---|
| Cora | label | 7.2 | 4.8 | 4.9 | +0.1 ± 2.2 |
| Cora | edge | 2.6 | 6.9 | 3.1 | -3.8 ± 2.4 |
| Amazon-Photo | label | 7.6 | 10.3 | 6.5 | -3.8 ± 4.5 |
| Amazon-Photo | edge | 4.2 | 11.3 | 4.8 | -6.4 ± 4.7 |
| WikiCS | label | 5.4 | 4.0 | 7.6 | +3.5 ± 2.4 |
| WikiCS | edge | 4.5 | 3.7 | 7.0 | +3.2 ± 2.5 |
| Roman-empire | label | 5.9 | 3.2 | 6.6 | +3.4 ± 1.4 |
| Roman-empire | edge | 0.2 | 0.2 | 0.7 | +0.4 ± 2.1 |

## Ablations (5 labels/class; LAC variant − LAC, mean over GCN and SAGE)

| Dataset | no reweighting | no anchors | no sparsification | equal weights | + eigenspace block |
|---|---|---|---|---|---|
| Cora | +0.3 ± 1.9 | -2.3 ± 1.9 | -1.4 ± 0.8 | -0.5 ± 1.2 | -1.5 ± 2.2 |
| Amazon-Photo | -0.5 ± 1.2 | +0.8 ± 2.2 | -0.1 ± 1.6 | -1.6 ± 2.2 | -0.5 ± 1.9 |
| Roman-empire | -0.9 ± 0.8 | -2.3 ± 0.9 | +0.3 ± 0.6 | +0.2 ± 0.7 | +0.5 ± 0.6 |
