# Stage 12 results

Main runs 3158 (0 errors); noise 0; dsens 0; cost 0.

Informative: Cora, Citeseer, PubMed, Coauthor-CS, Coauthor-Physics, Amazon-Photo, WikiCS

| Dataset | LAMC − K0 | Holm p | Wilcoxon p | full 20/cls | majority |
|---|---|---|---|---|---|
| Cora | +1.06 ± 2.00 (n=10) | 0.79 | 0.432 | 79.4 | 29.9 |
| Citeseer | +1.90 ± 1.93 (n=10) | 0.212 | 0.0488 | 66.9 | 22.1 |
| PubMed | +0.12 ± 1.27 (n=10) | 0.837 | 0.846 | 77.5 | 40.6 |
| Coauthor-CS | +4.83 ± 1.15 (n=10) | 3.27e-05 | 0.00195 | 90.9 | 22.1 |
| Coauthor-Physics | +1.13 ± 9.32 (n=2) | 0.79 | 0.5 | 93.4 | 51.6 |
| Amazon-Photo | +12.09 ± 2.58 (n=10) | 1.52e-05 | 0.00195 | 91.4 | 24.9 |
| WikiCS | +6.54 ± 4.86 (n=4) | 0.117 | 0.125 | 75.6 | 23.4 |

H1 False; H2 3/7 need 5 -> False; verdict NOT SUPPORTED; significantly worse on: []
H3 wins: {'K2': (3, 7, 0), 'sgbgc': (5, 7, 0), 'loukas': (6, 7, 0), 'LAC': (1, 7, 0), 'CGC': (2, 5, 1), 'LAGC': (2, 2, 0)}; H5 None; H6 None (mem_ok None, time 0/0)

| Dataset | K2 | sgbgc | loukas | LAC | CGC | LAGC | full |
|---|---|---|---|---|---|---|---|
| Cora | -0.3 ± 2.4 | +17.0 ± 2.3 | +17.2 ± 3.0 | +2.4 ± 2.9 | -2.7 ± 1.2 | +30.9 ± 1.4 | -1.1 ± 2.4 |
| Citeseer | +3.8 ± 2.3 | +8.6 ± 2.2 | +9.5 ± 2.6 | +1.6 ± 1.3 | +3.4 ± 2.5 | +13.8 ± 2.9 | +2.7 ± 1.9 |
| PubMed | -1.7 ± 1.8 | +2.7 ± 1.6 | +11.1 ± 3.0 | -0.0 ± 0.9 | +0.2 ± 1.2 | – | +0.2 ± 1.9 |
| Coauthor-CS | +3.2 ± 1.1 | +12.3 ± 1.7 | +40.1 ± 2.3 | +0.5 ± 1.0 | +0.2 ± 0.9 | – | +1.9 ± 1.4 |
| Coauthor-Physics | -0.1 ± 5.0 | +10.2 ± 21.6 | +22.5 ± 56.8 | -0.3 ± 3.7 | – | – | +0.9 ± 7.8 |
| Amazon-Photo | +2.9 ± 2.2 | +27.8 ± 4.6 | +28.9 ± 3.0 | +1.2 ± 1.2 | +10.9 ± 2.1 | – | -2.5 ± 1.6 |
| WikiCS | +0.6 ± 6.0 | +2.4 ± 5.0 | +33.1 ± 5.3 | -0.8 ± 5.9 | – | – | -5.9 ± 3.2 |
