# Stage 7 - Is there a few-label gap that coarsening fills and condensation cannot?

**Result: STOP (pre-registered rule).** With the same number of nodes as there are labels, condensation by CGC (WWW 2025, official code, tuned) is as accurate as or more accurate than our label-guided k-means coarsening (K2) on 6 of 8 datasets at 1–5 labels per class, and it is about 2.5× faster. The hypothesised gap at equal size does not exist.

**Exploratory (not part of the rule, needs its own test):** coarsening's real advantage is that it can make graphs *larger* than the number of labels, which CGC cannot. At 2% of the nodes, K2:
- reaches the full graph's accuracy at 1 label per class on six of the eight graphs;
- beats CGC's largest possible graph by 7–27 points on Cora (1 label/class), Amazon-Photo and Amazon-Computers.

It fails on the heterophilous Roman-empire.

- Protocol, written before any result (with Amendment 1, made before any evaluation run): [PROTOCOL.md](PROTOCOL.md)
- Research log: [LOG.md](LOG.md)
- Full tables (accuracy, GraphSAGE, ranks, contrasts, cost): [results/tables.md](results/tables.md)
- Code: [run.py](run.py), [cgc_adapter.py](cgc_adapter.py) (checked against CGC's published Cora result), [fastgnn.py](fastgnn.py) (checked against PyG), [analyze.py](analyze.py)

![Accuracy at 1 and 5 labels per class](figures/gap.png)

## Decision (K2 − CGC-tuned, both with #labels nodes, GCN, mean of 1 and 5 labels/class, 10 seeds)

| Dataset | Gain | 95% CI |
|---|---|---|
| Cora | −4.7 | ±5.7 |
| Citeseer | −2.6 | ±2.5 |
| PubMed | −4.1 | ±3.3 |
| Coauthor-CS | −10.3 | ±3.1 |
| Amazon-Photo | −11.9 | ±4.5 |
| Amazon-Computers | +6.0 | ±8.2 |
| Roman-empire | −6.0 | ±2.5 |
| Amazon-ratings | +2.1 | ±5.1 |

How the result compares with each rule:

| Rule | Needed | Measured | Met? |
|---|---|---|---|
| Go: datasets where K2 wins by ≥ 1 point with CI > 0 | at least 5 | 0 | no |
| Go: datasets losing by more than 2 points (CI entirely below −2) | none | 3 | no |
| Go: K2 time / CGC time | ≤ 2 | 2.54 | no |
| Stop: datasets with mean gain ≤ 0 | at least 5 | 6 | **yes** |

**Outcome: STOP.**

## What we learned

1. **At equal size, condensation wins at very few labels.** At 1 label per class the average rank among the size-matched methods is:

   | Method | Average rank (1 = best) |
   |---|---|
   | CGC-tuned | 1.5 |
   | CGC-default | 2.0 |
   | K0 | 3.1 |
   | K2 | 3.4 |

   With only 7–18 super-nodes, k-means clusters mix classes, while CGC builds one node per labelled node. At 5 labels per class, K2 has the best average rank (2.0 vs 2.2), but the gap is small and not significant.
2. **Pre-stated predictions:**
   - (1) K2 wins at 1 label: **wrong**.
   - (2) CGC catches up at 20 labels: **partly** — CGC was already level or ahead.
   - (3) Heterophilous graphs show small differences: **wrong for Roman-empire**, where label propagation hurts badly (K2 − K0 = −6 to −9 points).
   - (4) K2 at 2% approaches the full graph on PubMed and Coauthor-CS: **right for PubMed** and for CS at 1 label; 3 points short on CS at 5–20 labels.
3. **CGC is fragile across datasets.** With its own Cora settings it collapses to 26–32% on both Amazon graphs, and tuned on validation it still reaches only 35–56% on Amazon-Computers, where K2 at the same size reaches 63–76% at 5–20 labels per class. Its condensed graph also transfers poorly to GraphSAGE: at 5 and 20 labels, K2's graph is more accurate with SAGE on 12 of 16 dataset-budget pairs.
4. **The size limit is real and costly.** CGC cannot exceed #labels nodes. At 2% of nodes, K2 at 1 label per class is never more than 1 point below the full graph on Cora, Citeseer, PubMed, CS, Photo and Computers (−0.9 to +10.6), and is clearly above it on Cora (+10.6) and Citeseer (+4.0). One training epoch on that graph costs 2–43 ms, against 13–278 ms on the full graph.
5. **Cost.** K2 coarsening takes 0.5–4.5 s, except Coauthor-CS (24 s and 2.9 GB, from the PCA of 6,805 dense columns). CGC takes 0.07–0.6 s (CS: 7 s, 1.9 GB). K2 needs one setting (size); CGC needs four condensation settings plus trainer settings, tuned per dataset.

## Caveats

- Exploratory observations 3–4 were not the pre-registered question. They come from the same seeds that decided the outcome, so they must be confirmed on fresh seeds under a new protocol before being claimed.
- Time and memory were measured on a shared 2-CPU machine; from Amazon-Computers on, two workers ran in parallel.
- One condensation competitor (CGC). Bonsai's official code was not located; LAGC has no public code.
