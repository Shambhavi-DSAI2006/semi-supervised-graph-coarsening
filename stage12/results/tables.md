# Stage 12 results

Main runs 6480 (0 errors); noise 480; dsens 240; cost 373.

Informative: Cora, Citeseer, PubMed, Coauthor-CS, Coauthor-Physics, Amazon-Photo, Amazon-Computers, WikiCS, Roman-empire

| Dataset | LAMC − SmoothKM | Holm p | Wilcoxon p | full 20/cls | majority |
|---|---|---|---|---|---|
| Cora | +1.06 ± 2.00 (n=10) | 1 | 0.432 | 79.4 | 29.9 |
| Citeseer | +1.90 ± 1.93 (n=10) | 0.265 | 0.0488 | 66.9 | 22.1 |
| PubMed | +0.12 ± 1.27 (n=10) | 1 | 0.846 | 77.5 | 40.6 |
| Coauthor-CS | +4.83 ± 1.15 (n=10) | 5.45e-05 | 0.00195 | 90.9 | 22.1 |
| Coauthor-Physics | +0.48 ± 0.89 (n=10) | 1 | 0.322 | 93.7 | 50.8 |
| Amazon-Photo | +12.09 ± 2.58 (n=10) | 2.39e-05 | 0.00195 | 91.4 | 24.9 |
| Amazon-Computers | +10.38 ± 2.92 (n=10) | 0.000169 | 0.00195 | 81.7 | 38.6 |
| WikiCS | +7.06 ± 1.87 (n=10) | 0.000116 | 0.00195 | 76.0 | 23.0 |
| Roman-empire | +8.13 ± 0.76 (n=10) | 1.97e-08 | 0.00195 | 27.5 | 14.5 |
| Amazon-ratings | -2.07 ± 1.21 (n=10) | 0.0222 | 0.00977 | 25.8 | 37.8 |
| Squirrel-filtered | +0.47 ± 1.09 (n=10) | 1 | 0.432 | 30.5 | 34.1 |
| Actor | +2.00 ± 0.72 (n=10) | 0.000967 | 0.00195 | 22.9 | 26.2 |

H1 False; H2 5/9 need 7 -> False; verdict NOT SUPPORTED; significantly worse on: []
H3 wins: {'SmoothKM+LP': (4, 9, 0), 'sgbgc': (7, 9, 1), 'loukas': (9, 9, 0), 'AnchorKM': (2, 9, 1), 'CGC': (3, 7, 1), 'LAGC': (2, 2, 0)}; H5 False; H6 False (mem_ok False, time 5/12)

| Dataset | SmoothKM+LP | sgbgc | loukas | AnchorKM | CGC | LAGC | full |
|---|---|---|---|---|---|---|---|
| Cora | -0.3 ± 2.4 | +17.0 ± 2.3 | +17.2 ± 3.0 | +2.4 ± 2.9 | -2.7 ± 1.2 | +30.9 ± 1.4 | -1.1 ± 2.4 |
| Citeseer | +3.8 ± 2.3 | +8.6 ± 2.2 | +9.5 ± 2.6 | +1.6 ± 1.3 | +3.4 ± 2.5 | +13.8 ± 2.9 | +2.7 ± 1.9 |
| PubMed | -1.7 ± 1.8 | +2.7 ± 1.6 | +11.1 ± 3.0 | -0.0 ± 0.9 | +0.2 ± 1.2 | – | +0.2 ± 1.9 |
| Coauthor-CS | +3.2 ± 1.1 | +12.3 ± 1.7 | +40.1 ± 2.3 | +0.5 ± 1.0 | +0.2 ± 0.9 | – | +1.9 ± 1.4 |
| Coauthor-Physics | +0.4 ± 0.6 | +4.9 ± 3.0 | +18.1 ± 4.9 | -0.3 ± 0.6 | – | – | +0.2 ± 1.0 |
| Amazon-Photo | +2.9 ± 2.2 | +27.8 ± 4.6 | +28.9 ± 3.0 | +1.2 ± 1.2 | +10.9 ± 2.1 | – | -2.5 ± 1.6 |
| Amazon-Computers | -1.6 ± 2.5 | +18.6 ± 6.1 | +31.1 ± 4.5 | -0.4 ± 1.6 | +16.4 ± 3.5 | – | -7.8 ± 2.9 |
| WikiCS | -1.1 ± 3.0 | +1.7 ± 2.2 | +30.5 ± 3.0 | -2.4 ± 1.6 | – | – | -7.0 ± 1.9 |
| Roman-empire | +9.3 ± 1.0 | -0.9 ± 0.5 | +10.2 ± 1.3 | +1.6 ± 0.5 | -0.1 ± 0.4 | – | -0.4 ± 0.7 |
| Amazon-ratings | -2.6 ± 1.4 | +2.5 ± 1.9 | -1.8 ± 2.0 | -0.3 ± 1.7 | -1.0 ± 2.1 | – | +0.6 ± 2.0 |
| Squirrel-filtered | +5.7 ± 3.3 | +2.4 ± 1.5 | -0.4 ± 2.5 | +2.1 ± 2.0 | – | – | +4.6 ± 2.8 |
| Actor | +0.2 ± 1.3 | +0.3 ± 2.2 | +2.1 ± 2.3 | +0.0 ± 0.6 | – | – | +0.2 ± 1.1 |
noise ('cora', 'label', 'SmoothKM'): +0.50 ± 3.37
noise ('cora', 'label', 'AnchorKM'): -0.02 ± 3.01
noise ('cora', 'edge', 'SmoothKM'): +3.77 ± 3.57
noise ('cora', 'edge', 'AnchorKM'): -0.88 ± 2.49
noise ('photo', 'label', 'SmoothKM'): +15.49 ± 7.08
noise ('photo', 'label', 'AnchorKM'): +0.22 ± 3.49
noise ('photo', 'edge', 'SmoothKM'): +13.83 ± 5.37
noise ('photo', 'edge', 'AnchorKM'): +0.32 ± 2.47
noise ('wikics', 'label', 'SmoothKM'): +6.34 ± 2.17
noise ('wikics', 'label', 'AnchorKM'): +2.14 ± 1.56
noise ('wikics', 'edge', 'SmoothKM'): +2.49 ± 3.69
noise ('wikics', 'edge', 'AnchorKM'): -5.18 ± 2.30
noise ('roman_empire', 'label', 'SmoothKM'): +7.29 ± 0.94
noise ('roman_empire', 'label', 'AnchorKM'): +2.27 ± 1.34
noise ('roman_empire', 'edge', 'SmoothKM'): +10.08 ± 1.44
noise ('roman_empire', 'edge', 'AnchorKM'): +2.26 ± 1.24
cost ('cora', 'SmoothKM (float32)'): 0.25 s, 39 MB
cost ('cora', 'LAMC'): 0.36 s, 40 MB
cost ('cora', 'AnchorKM'): 0.21 s, 54 MB
cost ('cora', 'sgbgc'): 0.54 s, 60 MB
cost ('cora', 'loukas'): 1.53 s, 82 MB
cost ('cora', 'LAGC'): 0.80 s, 156 MB
cost ('citeseer', 'SmoothKM (float32)'): 0.69 s, 152 MB
cost ('citeseer', 'LAMC'): 0.68 s, 48 MB
cost ('citeseer', 'AnchorKM'): 0.36 s, 159 MB
cost ('citeseer', 'sgbgc'): 0.41 s, 124 MB
cost ('citeseer', 'loukas'): 1.48 s, 162 MB
cost ('citeseer', 'LAGC'): 2.41 s, 370 MB
cost ('pubmed', 'SmoothKM (float32)'): 1.79 s, 159 MB
cost ('pubmed', 'LAMC'): 4.99 s, 215 MB
cost ('pubmed', 'AnchorKM'): 2.50 s, 269 MB
cost ('pubmed', 'sgbgc'): 2.75 s, 138 MB
cost ('pubmed', 'loukas'): 12.07 s, 187 MB
cost ('pubmed', 'LAGC'): 68.21 s, 4450 MB
cost ('cs', 'SmoothKM (float32)'): 8.97 s, 985 MB
cost ('cs', 'LAMC'): 6.52 s, 230 MB
cost ('cs', 'AnchorKM'): 3.89 s, 1141 MB
cost ('cs', 'sgbgc'): 9.77 s, 1044 MB
cost ('cs', 'loukas'): 13.71 s, 1051 MB
cost ('physics', 'SmoothKM (float32)'): 29.83 s, 2279 MB
cost ('physics', 'LAMC'): 21.26 s, 423 MB
cost ('physics', 'AnchorKM'): 14.25 s, 2538 MB
cost ('physics', 'sgbgc'): 17.42 s, 2277 MB
cost ('physics', 'loukas'): 40.59 s, 2379 MB
cost ('photo', 'SmoothKM (float32)'): 0.66 s, 80 MB
cost ('photo', 'LAMC'): 3.15 s, 116 MB
cost ('photo', 'AnchorKM'): 0.90 s, 251 MB
cost ('photo', 'sgbgc'): 5.87 s, 104 MB
cost ('photo', 'loukas'): 11.31 s, 151 MB
cost ('computers', 'SmoothKM (float32)'): 1.53 s, 106 MB
cost ('computers', 'LAMC'): 6.89 s, 263 MB
cost ('computers', 'AnchorKM'): 2.08 s, 535 MB
cost ('computers', 'sgbgc'): 28.10 s, 193 MB
cost ('computers', 'loukas'): 30.49 s, 449 MB
cost ('wikics', 'SmoothKM (float32)'): 0.81 s, 49 MB
cost ('wikics', 'LAMC'): 3.26 s, 158 MB
cost ('wikics', 'AnchorKM'): 1.43 s, 459 MB
cost ('wikics', 'sgbgc'): 28.27 s, 173 MB
cost ('wikics', 'loukas'): 21.81 s, 395 MB
cost ('roman_empire', 'SmoothKM (float32)'): 1.97 s, 67 MB
cost ('roman_empire', 'LAMC'): 5.38 s, 262 MB
cost ('roman_empire', 'AnchorKM'): 2.45 s, 210 MB
cost ('roman_empire', 'sgbgc'): 5.15 s, 201 MB
cost ('roman_empire', 'loukas'): 12.70 s, 142 MB
cost ('amazon_ratings', 'SmoothKM (float32)'): 2.26 s, 75 MB
cost ('amazon_ratings', 'LAMC'): 6.84 s, 270 MB
cost ('amazon_ratings', 'AnchorKM'): 3.17 s, 239 MB
cost ('amazon_ratings', 'sgbgc'): 4.24 s, 137 MB
cost ('amazon_ratings', 'loukas'): 13.80 s, 160 MB
cost ('squirrel_filtered', 'SmoothKM (float32)'): 0.36 s, 39 MB
cost ('squirrel_filtered', 'LAMC'): 0.41 s, 26 MB
cost ('squirrel_filtered', 'AnchorKM'): 0.23 s, 98 MB
cost ('squirrel_filtered', 'sgbgc'): 1.16 s, 58 MB
cost ('squirrel_filtered', 'loukas'): 5.91 s, 89 MB
cost ('actor', 'SmoothKM (float32)'): 0.61 s, 58 MB
cost ('actor', 'LAMC'): 0.99 s, 67 MB
cost ('actor', 'AnchorKM'): 0.55 s, 82 MB
cost ('actor', 'sgbgc'): 3.02 s, 78 MB
cost ('actor', 'loukas'): 4.76 s, 103 MB
dim ('citeseer', 32): -0.57 ± 2.16
dim ('citeseer', 128): -1.76 ± 2.92
dim ('cora', 32): -1.39 ± 3.07
dim ('cora', 128): +1.92 ± 1.52
dim ('photo', 32): -0.25 ± 1.24
dim ('photo', 128): +0.03 ± 1.82
dim ('roman_empire', 32): +0.14 ± 1.28
dim ('roman_empire', 128): -0.13 ± 1.09
