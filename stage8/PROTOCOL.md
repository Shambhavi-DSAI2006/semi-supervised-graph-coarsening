# Stage 8 protocol — A general coarsening method for graphs with few labels

*Written and committed before any Stage 8 evaluation-seed run. The method was frozen first (`method.py`, this commit); design choices were made only on development seeds 96–99, using validation accuracy (`dev.py`, `results/dev.jsonl`, never reported as results). Later changes go under "Amendments".*

## Goal

One coarsening method for **any** graph (sparse or dense, homophilous or heterophilous) when only a few labels are known. It must be more accurate than the **best coarsening method that uses no labels**, while being efficient and robust to noise.

## The method (LAC), and the failure each part answers

| Part | What it does | Why (measured earlier) |
|---|---|---|
| 1. Compact features | randomized truncated SVD of the raw features (64 dims) | dense PCA of smoothed features cost 24 s and 2.9 GB on Coauthor-CS (Stage 7) |
| 2. Edge reweighting | each edge weighted by how similar its two endpoints, and their neighbourhoods, are (cosine; + 0.05) | hop-distance grouping failed on dense graphs (Stage 2b); dissimilar edges mislead on heterophilous graphs |
| 3. Separate scales | own features, 1-hop and 2-hop averages (over reweighted edges) kept as separate blocks | averaging with neighbours failed on heterophilous graphs (GCN on Roman-empire) |
| 4. Label-chosen weights | with ≥ 2 labels per class: block weights from leave-one-out nearest-class-mean accuracy on the labelled nodes. Otherwise: label-free weights from feature homophily (whether linked nodes are more similar than random pairs) | one method that adapts to the graph type |
| 5. Seeded k-means (anchors) | with ≥ 2 labels per class: each labelled node (or a class-pure group when labels exceed half the budget) is a fixed cluster centre that pulls in similar unlabelled nodes. Labelled nodes of different classes never share a super-node | training labels outvoted by merging (Stages 4, 7) |
| 6. Sparsified super-edges | keep each super-node's 10 strongest super-edges | crowded coarse graphs caused over-smoothing on dense graphs (Stage 2b) |

**Tested in development and dropped:** a cheap eigenspace block (block power iteration on the reweighted operator, no Laplacian eigendecomposition). It lowered validation accuracy on most development runs. It is kept as an option (`use_eig=True`) and will be reported as an ablation.

## Baselines

- **K0:** k-means on PCA of 2-hop-smoothed features. The strongest label-free method in Stages 5–7, and the primary comparison.
- **Loukas / SCAL:** label-free variation-neighbourhood coarsening.
- **SGBGC:** the paper's method as released.
- **K2:** label-guided k-means (Stage 6).
- **CGC:** condensation, official code, with Stage 7's validation-tuned settings, at its largest possible size (one node per label). Not run on WikiCS (no tuned settings).
- **Full graph:** reference.

## Data, labels, sizes

- **Datasets (9):**
  - sparse homophilous: Cora, Citeseer, PubMed;
  - dense or wide homophilous: Coauthor-CS, Amazon-Photo, Amazon-Computers, WikiCS;
  - heterophilous: Roman-empire, Amazon-ratings.
- **Labels:** 1, 5, 20 per class. **Size:** 2% of nodes for all coarsening methods (Loukas and SGBGC: closest size their algorithms reach).
- **Splits:** random per seed (1,000 test, 500 validation). **Seeds:** 60–69, not used before.
- **GNNs:** GCN and GraphSAGE (Stage 2 settings, sparse implementation from Stage 7). Full graph, K0 and LAC: both GNNs; others: GCN.
- **Measured:** test accuracy; coarsening time; peak extra memory during coarsening; small-graph nodes and edges.

## Noise test

- **Datasets:** Cora, Amazon-Photo, WikiCS, Roman-empire. **Labels:** 20 per class. **Seeds:** 60–69. **Methods:** full graph, K0, LAC (GCN and SAGE).
- **Label noise:** 20% of training labels flipped to a random other class.
- **Edge noise:** random edges added, equal to 20% of the edge count.
- **Robustness** = accuracy drop from clean to noisy, paired per seed.

## Decision rule

Informative dataset: the full graph's best accuracy (GCN or SAGE) at 20 labels per class is at least 5 points above always guessing the majority test class.

Gain = LAC − K0, paired per seed, averaged over 5 and 20 labels per class and both GNNs, with a 95% CI over 10 seeds.

| Outcome | Condition |
|---|---|
| **GO** | CI lower bound > 0 on at least two thirds of informative datasets; **no** informative dataset with CI entirely below −2; median (over datasets) coarsening time of LAC ≤ 2× K0's; median peak memory of LAC ≤ K0's |
| **STOP** | mean gain ≤ 0 on at least half of the informative datasets |
| **INCONCLUSIVE** | otherwise |

**Reported, not in the rule:**
- 1 label per class;
- LAC vs Loukas, SGBGC, K2, CGC and the full graph;
- noise robustness (LAC drop vs K0 drop);
- ablations on Cora, Amazon-Photo and Roman-empire at 5 labels per class, seeds 60–69, GCN and SAGE (no reweighting, no anchors, no sparsification, equal weights, with the eigenspace block).

**Pre-stated predictions:**
1. LAC beats K0 most clearly on heterophilous and dense graphs and at 5 labels per class.
2. It is close to K0 on Cora/Citeseer/PubMed.
3. At 1 label per class it is close to K0.
4. With GraphSAGE it beats the full graph on Roman-empire.

## Amendments

### Amendment 1 (during the run, while testing the analysis script on partial results)

K0 (and K2) reuse a cached feature embedding within a seed, as in Stage 7. The Stage 8 runner, unlike Stage 7's, does not add the cached cost back. So K0's time and memory are only complete in its first run per seed (1 label per class, GCN), and near zero afterwards.

The analysis therefore measures K0's time and memory from those first runs. K2's cost cannot be separated and is not reported. Accuracies are unaffected. Disclosure: the partial check had shown LAC 105 MB vs K0 0 MB (median), which is how the problem was noticed.
