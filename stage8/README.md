# Stage 8 - LAC: a general coarsening method for graphs with few labels

**Outcome under the pre-registered rule: INCONCLUSIVE.** LAC beats the best label-free coarsening (feature k-means, K0) clearly on **5 of 8** informative graphs, all of them dense or heterophilous. On the three sparse citation graphs it is level (+0.8 to +1.2, CIs include 0). It is never significantly worse. The rule needed 6 of 8.

- Protocol, written before any evaluation-seed run, with Amendment 1: [PROTOCOL.md](PROTOCOL.md)
- Method (frozen before testing): [method.py](method.py)
- Full tables: [results/tables.md](results/tables.md)
- Development log (seeds 96–99, validation only): [results/dev.jsonl](results/dev.jsonl)

## The method

1. **Compact features:** randomized truncated SVD of the raw features (64 dimensions).
2. **Edge reweighting:** each edge is weighted by how similar its endpoints and their neighbourhoods are.
3. **Separate scales:** own features, 1-hop and 2-hop averages are kept as separate blocks.
4. **Label-chosen weights:** the few labels choose each block's weight (leave-one-out). With 1 label per class, a label-free feature-homophily check sets the weights instead.
5. **Seeded k-means:** with ≥ 2 labels per class, each labelled node is a fixed cluster centre that pulls in similar unlabelled nodes. Labelled nodes of different classes never share a super-node.
6. **Sparsified super-edges:** keep each super-node's 10 strongest super-edges.

The supervisor's eigenspace idea (block power iteration, no Laplacian eigendecomposition) was tested and is not used. It did not help in development or in the ablation.

## Main result (LAC − K0; 5 and 20 labels/class, GCN + SAGE, 10 seeds)

| Dataset | Type | Gain | 95% CI |
|---|---|---|---|
| Cora | sparse, homophilous | +0.8 | ±2.1 |
| Citeseer | sparse, homophilous | +1.0 | ±2.0 |
| PubMed | sparse, homophilous | +1.2 | ±2.5 |
| Coauthor-CS | wide features | **+2.5** | ±1.1 |
| Amazon-Photo | dense | **+8.8** | ±2.4 |
| Amazon-Computers | dense | **+16.0** | ±4.3 |
| WikiCS | dense | **+8.6** | ±1.8 |
| Roman-empire | heterophilous | **+10.1** | ±1.0 |
| Amazon-ratings | heterophilous | −2.3 | ±2.0 (uninformative: full graph below majority guessing) |

**Other comparisons (GCN, 5 and 20 labels/class):**
- **vs Loukas/SCAL:** better on all 8 informative graphs, by 3–33 points.
- **vs SGBGC:** better on 6 of 8. Worse on WikiCS (−3.6) and Roman-empire (−3.1), where SGBGC (labelled nodes only) is a strong baseline.
- **vs the full graph:** within ±1.3 on the citation graphs, Coauthor-CS and Roman-empire; below it on the dense Amazon/WikiCS graphs (−2 to −7) while using 2% of the nodes.
- **At 1 label per class:** level with K0 on citation graphs; ahead on Coauthor-CS, Amazon, WikiCS and Roman-empire (+3 to +8; CIs include 0 except Roman-empire).

## Cost (median coarsening time)

- **Coauthor-CS:** LAC 5.3 s vs K0 15.1 s, Loukas 13.3 s, SGBGC 9.0 s.
- **Cora / Citeseer:** LAC 0.2–0.3 s vs K0 0.4–1.2 s.
- **Other graphs:** LAC is 1.4–2× slower than K0 (1–6 s), but 3–20× faster than Loukas and SGBGC on the dense graphs.
- **Median over datasets:** LAC/K0 = 1.20.

**Peak memory:** measured as growth of process memory. This was unreliable in one long-running process: about half of all runs show 0 MB. Where it registered on the widest graph (Coauthor-CS), LAC used 952 MB vs K0's 2,856 MB. On Amazon/WikiCS, LAC used more than K0. The memory condition of the rule is therefore not meaningfully tested.

## Noise (20 labels/class; accuracy drop, LAC drop − K0 drop)

| | Cora | Amazon-Photo | WikiCS | Roman-empire |
|---|---|---|---|---|
| 20% random edges added | **−3.8 ± 2.4** (LAC more robust) | **−6.4 ± 4.7** (more robust) | +3.2 ± 2.5 (less robust) | +0.4 ± 2.1 |
| 20% labels flipped | +0.1 ± 2.2 | −3.8 ± 4.5 | +3.5 ± 2.4 (less robust) | +3.4 ± 1.4 (less robust) |

- **Edge noise:** LAC is clearly more robust on Cora and Photo, less on WikiCS.
- **Label noise:** LAC is less robust on WikiCS and Roman-empire. Anchors keep each label separate, so wrong labels are not outvoted.

## Ablations (5 labels/class; variant − LAC)

- **Removing anchors** costs 2.3 points on Cora and on Roman-empire.
- **Removing sparsification** costs 1.4 on Cora.
- **Reweighting, learned weights and the eigenspace block:** no clear effect.

## Predictions

| Prediction | Outcome |
|---|---|
| 1. Biggest gains on dense and heterophilous graphs | right |
| 2. Close to K0 on citation graphs | right |
| 3. Close to K0 at 1 label/class | mostly right; ahead on dense/heterophilous graphs |
| 4. Beats the full graph on Roman-empire with SAGE | wrong (48.2 vs 54.2 at 20 labels/class) |

## Caveats

- One graph size (2% of nodes).
- Design constants were chosen on development seeds of 4 of the 9 datasets (Cora, Photo, Roman-empire, WikiCS).
- Memory measurement unreliable.
- CGC not run on WikiCS.
