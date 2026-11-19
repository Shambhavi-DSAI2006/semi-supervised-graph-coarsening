# Stage 8 log

## 2026-11-19 — design on development seeds (96–99, validation only)

- **v1:** random projection + edge reweighting + 3 scale blocks + eigenspace block + singleton anchors + sparsified edges.
  - Worse than K0 on Cora.
  - Better at 5 labels/class on Photo, Roman-empire and WikiCS.
  - Eigenspace block usually hurt.
- **v2:** label-free fallback weights from feature homophily. Mis-set on Cora and Photo (estimate 0.12–0.23), so a threshold rule was added (0.05–0.10; constants set on dev seeds).
- **v3:**
  - Eigenspace block off by default.
  - Seeded k-means instead of singleton anchors.
  - Anchors hurt at 1 label/class, so they are used only with ≥ 2 labels per class.
- **v4:**
  - Randomized SVD instead of random projection.
  - Vectorised updates (accuracy identical, faster).
  - Frozen and committed (338dbd5) with the protocol.

## 2026-11-19/20 — evaluation (seeds 60–69)

- **Runs:** main 2,670, ablation 300, noise 480; 0 errors. Two workers on disjoint datasets.
- **Amendment 1:** K0's cached embedding meant only its first run per seed had full cost. The analysis uses those runs. Noticed on partial results (LAC 105 MB vs K0 0 MB median).
- **Outcome: INCONCLUSIVE.** CI > 0 on 5 of 8 informative datasets (need 6); none below −2; time ratio 1.20.
- **Memory:** the RSS-growth measure gives 0 MB for about half the runs, so it is not informative except on Coauthor-CS (LAC 952 MB vs K0 2,856 MB).
- **Noise:** mixed. LAC is more robust to added edges on Cora and Photo, but less robust to flipped labels on WikiCS and Roman-empire (anchors preserve wrong labels).
