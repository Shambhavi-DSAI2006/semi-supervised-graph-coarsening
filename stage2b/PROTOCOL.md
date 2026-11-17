# Stage 2b protocol — Does "keep the unlabelled nodes" hold beyond the paper's datasets?

*Written before any Stage 2b result. Changes go under "Amendments" with a reason.*

## Question

Stage 2 found that SGBGC loses accuracy at low label rates mainly because it **discards unlabelled nodes**: keeping them (SGBGC-keep) gained +7.2 points on Cora and +4.2 on Citeseer. Both are citation graphs that the SGBGC paper also uses. Does the finding hold on graphs the paper never used, from other domains?

**H1 (unchanged from Stage 2).** At low label rates, SGBGC-keep beats SGBGC as released.

## Datasets (none used in the SGBGC paper)

| Dataset | Nodes | Classes | Domain | Neighbours share class? |
|---|---|---|---|---|
| Amazon-Photo | 7,650 | 8 | co-purchase | mostly (homophilous) |
| Amazon-Computers | 13,752 | 10 | co-purchase | mostly |
| WikiCS | 11,701 | 10 | Wikipedia links | mostly |
| Roman-empire | 22,662 | 18 | word dependencies | mostly not (heterophilous) |
| Amazon-ratings | 24,492 | 5 | co-purchase | mostly not |

## Methods (identical code to Stage 2)

- **SGBGC** (M2): the released algorithm; drops balls without a visible label.
- **SGBGC-keep** (M3): the same algorithm, keeping every node (Stage 2 implementation, with its small-component rule from Amendment 1).
- **Full graph** (M1): GCN on the original graph with the same labels (reference).

## Setup

- **Label budgets:** 5 per class, 20 per class, 10% of nodes, the whole label pool (as in Stage 2).
- **Sizes:** keep 30% and 10% of nodes (as in Stage 2).
- **Splits:** a new uniform random split per seed (1,000 test, 500 validation), as in Stages 4–7. Labels for coarsening and training come only from the remaining nodes.
- **Seeds:** 50–59 (not used before).
- **GCN:** 2 layers, 64 hidden, dropout 0.5, Adam lr 0.01, weight decay 5e-4, 200 epochs — Stage 2's settings. Implemented with the sparse GCN of Stage 7 (checked equal to PyG to 2·10⁻⁶), validation checked every 5 epochs on the original graph.
- **Recorded:** test accuracy, super-nodes, original nodes kept, coarsening time.

## Decision rule (Stage 2's H1 rule, per dataset)

Gap = SGBGC-keep − SGBGC, mean over the low-label budgets (5 and 20 per class) and both sizes (4 cells × 10 seeds), with a 95% CI over seeds.

| Per dataset | Condition |
|---|---|
| Supported | gap ≥ 2 points |
| Refuted | gap ≤ 1 point |
| Unclear | otherwise |

**Floor check (Stage 3 lesson).** A dataset is **uninformative** if the full-graph GCN at 20 labels per class is less than 5 points above always guessing the most common test class; it is reported but not counted.

**Overall:** H1 **generalises** if it is supported on every informative dataset except at most one; it **does not generalise** if it is refuted on at least half of the informative datasets; otherwise **mixed**.

**Pre-stated prediction:** supported on Amazon-Photo, Amazon-Computers and WikiCS; the heterophilous graphs uninformative (as in Stage 3).

## Amendments

### Amendment 1 (before any evaluation-seed run)

A timing run on seed 99 (validation only, `results/smoke*.jsonl`, never reported) showed SGBGC coarsening takes 5–65 s per run (Amazon-Computers slowest), so the full design would take about 5–8 hours on this 2-CPU machine. The decision uses only the low-label budgets, so:

- **5 and 20 labels per class** (the decision budgets): all 10 seeds (50–59), as planned.
- **10% of nodes and the whole label pool** (reported only, for the trend): 3 seeds (50–52).

The decision rule is unchanged. Disclosure: the timing run also showed validation accuracies on seed 99; nothing in the rule, datasets or methods was changed after seeing them.
