# Stage 2b research log

## 2026-11-17 — setup

- Requested by Shambhavi: repeat Stage 2's "keep the unlabelled nodes" test (SGBGC vs SGBGC-keep) on datasets the SGBGC paper does not use.
- Datasets available here and not in the paper:
  - Amazon-Photo, Amazon-Computers (co-purchase);
  - Roman-empire, Amazon-ratings (heterophilous);
  - WikiCS. Its PyG download URL was blocked (403), so data.json was taken from the authors' GitHub repository (pmernyei/wiki-cs-dataset) and loaded with PyG's WikiCS class (undirected).
- Code reused unchanged from Stage 2 (`coarsen.run_method`, `train.coarse_graph`, `data.sample_train`). Training uses Stage 7's sparse GCN with Stage 2's hyperparameters.
- Timing run (seed 99, validation only): SGBGC-keep produces the target sizes (e.g. Amazon-Computers 4,327 / 1,651 super-nodes at 0.3 / 0.1). SGBGC as released keeps only the labelled nodes at 5 and 20 labels/class (e.g. 192 of 13,752 nodes).
  - Unexpected: on Amazon-Photo, Amazon-Computers and WikiCS, SGBGC-keep's validation accuracy was *lower* than SGBGC's on this seed. Not acted on (single dev seed); the rule decides on seeds 50–59.
- Amendment 1: trend budgets (10%, pool) reduced to 3 seeds for time.

## 2026-11-17 — results

- 650 runs, 0 errors (500 decision runs + 150 trend runs); two parallel workers on disjoint datasets.
- **Outcome under the rule: DOES NOT GENERALISE.** H1 is refuted on all 4 informative datasets:
  - Amazon-Photo −6.0 ± 2.1;
  - Amazon-Computers −19.4 ± 8.2;
  - WikiCS −17.3 ± 3.0;
  - Roman-empire −13.9 ± 1.1.
  - Amazon-ratings is uninformative (full-graph GCN 27.3% vs majority 36.0%).
- The pre-stated prediction was wrong. The seed-99 timing run had already hinted at this; the rule was not changed.
- Exploratory diagnostic (`diagnose.py`, seed 50) points to SGBGC-keep's distance-only grouping:
  - on dense graphs: dense coarse graphs, 25–40% of training labels outvoted, mixed balls on Computers and WikiCS;
  - on heterophilous graphs: very mixed balls.
- Meanwhile, SGBGC as released (labelled nodes only) is a strong baseline when features are informative.
- This revises the reading of Stage 2: "keep unlabelled nodes" is not a general fix; its benefit depends on the grouping.
