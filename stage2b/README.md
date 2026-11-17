# Stage 2b - Does "keep the unlabelled nodes" hold beyond the paper's datasets?

**Result: no (pre-registered rule: DOES NOT GENERALISE).** Stage 2 found that keeping unlabelled nodes improves SGBGC at low label rates on Cora (+7.2) and Citeseer (+4.2). On five graphs the SGBGC paper never used, it **hurts** on all four informative ones, by 6 to 19 points. My prediction (supported on the three homophilous graphs) was wrong.

- Protocol, written before any result (Amendment 1 before any evaluation run): [PROTOCOL.md](PROTOCOL.md)
- Log: [LOG.md](LOG.md) · Full tables: [results/tables.md](results/tables.md) · Code: [run.py](run.py), [analyze.py](analyze.py), [diagnose.py](diagnose.py)

## Decision (gap = SGBGC-keep − SGBGC, mean over 5 and 20 labels/class and both sizes, 10 seeds)

| Dataset | Domain | Gap | 95% CI | H1 |
|---|---|---|---|---|
| Amazon-Photo | co-purchase | −6.0 | ±2.1 | refuted |
| Amazon-Computers | co-purchase | −19.4 | ±8.2 | refuted |
| WikiCS | Wikipedia links | −17.3 | ±3.0 | refuted |
| Roman-empire | word dependencies (heterophilous) | −13.9 | ±1.1 | refuted |
| Amazon-ratings | co-purchase (heterophilous) | +1.4 | ±2.0 | uninformative: full-graph GCN (27.3%) is below majority guessing (36.0%) |

For comparison, Stage 2 on the paper's datasets gave Cora +7.2 ± 1.5 and Citeseer +4.2 ± 2.6.

## Selected settings (test accuracy %)

| Dataset | Labels | Keep | Full graph | SGBGC | SGBGC-keep |
|---|---|---|---|---|---|
| Amazon-Photo | 20 / class | 30% | 91.1 | 89.0 | 85.8 |
| Amazon-Photo | 20 / class | 10% | 91.1 | 89.0 | 73.2 |
| Amazon-Computers | 20 / class | 30% | 83.3 | 79.8 | 60.6 |
| WikiCS | 20 / class | 30% | 74.6 | **75.7** | 63.8 |
| Roman-empire | 20 / class | 30% | 27.0 | **29.2** | 17.4 |

With 5 or 20 labels per class, SGBGC as released keeps only the labelled nodes (e.g. 159 of 7,650 on Amazon-Photo). It still nearly matches the full graph, and beats it on WikiCS and Roman-empire. With the whole label pool, SGBGC keeps almost every node and the two versions are within 1 point everywhere.

## Why (exploratory diagnostic, seed 50, 20 labels/class; not part of the rule)

| Dataset | Neighbours per node | Same-class edges | Super-edges per super-node (keep, 10%) | Labelled super-nodes / labels (keep, 10%) | Ball purity (keep, 10%) |
|---|---|---|---|---|---|
| Cora | 3.9 | 81% | 6.6 | 101 / 140 | 0.80 |
| Citeseer | 2.7 | 74% | 2.4 | 105 / 120 | 0.78 |
| Amazon-Photo | 31.1 | 83% | 42.0 | 106 / 160 | 0.81 |
| Amazon-Computers | 35.8 | 78% | 44.2 | 146 / 200 | 0.69 |
| WikiCS | 36.9 | 65% | 43.1 | 120 / 200 | 0.57 |
| Roman-empire | 2.9 | 5% | 2.2 | 360 / 360 | 0.24 |

1. **SGBGC as released is not as weak as Stage 2 suggested.** With few labels it trains on the labelled nodes alone: one super-node each, so no label is lost and no features are mixed. Prediction still uses the full graph. Where node features are informative, this is a strong baseline, close to the full graph.
2. **SGBGC-keep groups nodes by hop distance only**, which breaks in two ways:
   - **Dense graphs** (31–37 neighbours per node vs 3–4 on Cora/Citeseer): the coarse graph becomes dense too (42–55 super-edges per super-node). Merging also outvotes 25–40% of the training labels (e.g. WikiCS: 200 labels → 120 labelled super-nodes), and on Computers and WikiCS the balls mix classes.
   - **Heterophilous graphs** (Roman-empire, 5% same-class edges): nearby nodes have different classes, so the balls are badly mixed (purity 0.24).
3. **Lesson:** keeping unlabelled nodes helps only if the grouping is good. Grouping by graph distance alone works on sparse, homophilous citation graphs (the paper's setting) but not in general.

This agrees with later stages:
- Stage 4: lost training labels hurt.
- Stage 5: feature-based grouping beat structure-based grouping.
- Stage 7: CGC's one-node-per-label design was strong at small sizes.

## Caveats

- One GNN (GCN) with Stage 2's settings; the 10% and whole-pool budgets use 3 seeds (Amendment 1).
- The diagnostic uses one seed and is descriptive. It shows the factors that differ between datasets but does not separate their individual effects.
- Splits here are random per seed; Stage 2 used the Planetoid public split.
