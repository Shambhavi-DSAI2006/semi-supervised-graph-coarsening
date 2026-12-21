# Stage 12 protocol: confirmatory replication of M11 (LAMC) on fresh seeds, with LAGC and new heterophilous graphs

*Written and committed before any Stage 12 evaluation-seed run (seeds 110–119). Development used seeds 90–92 only (`dev.py`, `dev/dev.jsonl`).*

## Why this stage exists
1. **Lost data.** The Stage 10 and Stage 11 code and raw results were lost with a replaced workspace (summaries survive in the project findings docs). M11 was rebuilt from the session record (`../stage11/method.py`). The rebuild reproduces the Stage 11 development numbers exactly on the same seeds: Cora +4.5 and Citeseer +1.4 over K0, as in the Stage 11 disclosure.
2. **A clean confirmatory test.** The pre-registered Stage 11 verdict was "not supported, narrowly". Stage 12 repeats the same decision rules on fresh seeds and adds what Stage 11 lacked: LAGC, more heterophilous graphs, a dimension-sensitivity check, and a speed fix.

The method is named **LAMC (Label-Anchored Multi-view Coarsening)**; M11 is its development name.

## The method (frozen)
LAMC = M11 (Stage 11, `../stage11/method.py`) with the options `anchor_cap="full", embed="op_svd", reweight=False, hp_block=True, rsvd_iter=4`. One speed variant may replace it, chosen by the rule below.

**Speed-variant rule (fixed before the F1/F2 development results were seen):**
- **Candidates:**
  - F1: Cholesky-QR inside the power iterations;
  - F2: F1 plus reducing the weighted embedding to 64 dimensions before k-means;
  - S1/S2 (shared basis) were already rejected on development seeds: Citeseer −1.1 and −0.5 vs M11's +1.4.
- **The rule:** use the fastest candidate whose development mean gain over K0-f32 is within 0.5 points of M11's on each of Cora, Citeseer, Amazon-Photo and Roman-empire. If none qualifies, use M11 unchanged. The choice is recorded in LOG.md before the first evaluation run.

## Datasets
- **The 10 from Stage 11:** Cora, Citeseer, PubMed, Coauthor-CS, Coauthor-Physics, Amazon-Photo, Amazon-Computers, WikiCS, Roman-empire, Amazon-ratings.
- **Two heterophilous additions** (Platonov et al., 2023): Squirrel-filtered (2,223 nodes, 5 classes) and Actor (7,600 nodes, 5 classes).
- Chameleon-filtered (890 nodes) is too small for the fixed split of 1,000 test and 500 validation nodes, so it is excluded.

**Informative:** the full-graph GCN accuracy at 20 labels per class is at least 10 points above always guessing the majority test class. Uninformative datasets are reported but excluded from the decision rules.

## Settings
- **Sizes:** 2% and 0.5% of nodes, with at least as many super-nodes as classes: size = max(⌊r·n⌋, number of classes), the same for every method.
- **Labels:** 1, 5 and 20 per class.
- **Seeds:** 110–119 (never used before), with random splits: 1,000 test and 500 validation nodes. Validation is used only for early stopping.
- **GNN trainer:** as in Stages 8–11.

## Methods (GNN)

| Method | GNN | Notes |
|---|---|---|
| **LAMC** | GCN, SAGE | frozen above |
| **K0** | GCN, SAGE | float32 embedding on every dataset (Stages 10–11: indistinguishable from float64; float64 runs out of memory on Physics) |
| K2 | GCN | K0 plus label propagation |
| SGBGC | GCN | released code |
| Loukas | GCN | variation neighbourhoods |
| LAC | GCN | Stage 8, frozen at 338dbd5 |
| CGC | GCN | Stage 8 validation-tuned settings; only where tuned settings exist (not WikiCS, Physics, Squirrel, Actor). Its graph has as many nodes as labels |
| LAGC | GCN | `lagc_adapter.py`: official update rule, initialisation, iterations and published tuned parameters (nearest published ratio, ties to the smaller); only our training labels enter the objective; evaluated by our pipeline. Run on Cora and Citeseer only: its dense n × n Laplacian and O(n²k)-per-iteration updates exceed the 7 GB / 2-core budget beyond about 5,000 nodes, which is measured once on PubMed in the cost runs |
| Full graph | GCN | reference |

## Hypotheses and decision rules (identical to Stage 11)
Gains are paired per seed, with 95% t-intervals over 10 seeds. **Main gain** = LAMC − K0, averaged over sizes {2%, 0.5%}, labels {1, 5, 20} and GCN + SAGE.

| Hypothesis | Rule |
|---|---|
| **H1 Never worse (primary)** | main-gain CI lower bound > −1.0 on every informative dataset |
| **H2 Better on most** | main-gain CI lower bound > 0 on at least 70% of informative datasets, rounded up |
| **H3 Better than existing methods (GCN)** | for each of K2, SGBGC and Loukas: LAMC − method has CI lower bound > 0 on more than half of the informative datasets. LAGC and CGC are reported, with the same test, where they run |
| **H5 Label noise** | 20% of training labels flipped, 20 labels per class, 2%, GCN + SAGE: LAMC − K0 CI lower bound > −1.0 on Cora, Amazon-Photo, WikiCS and Roman-empire |
| **H6 Cost** | fresh process per run, 5 labels per class, both sizes, seeds 110–112: median peak extra memory of LAMC ≤ K0-f32 on every dataset, and median time ≤ 1.5 × K0-f32 on at least 80% of datasets |

**Overall verdict:** supported if H1 and H2 hold; partly supported if exactly one holds; otherwise not supported.

**Reported, not in the rules:**
- every cell;
- edge noise (20% random edges, same four datasets);
- Holm-adjusted and Wilcoxon p-values;
- LAMC − LAC;
- the full-graph gap;
- **dimension sensitivity:** LAMC with d ∈ {32, 64, 128}, GCN, 5 labels per class, both sizes, all 10 seeds, on Cora, Citeseer, Amazon-Photo and Roman-empire.

## Pre-stated predictions
1. H1 holds or fails only on a sparse citation graph (PubMed or Citeseer), as in Stage 11.
2. The largest gains are on dense graphs and Roman-empire. The new heterophilous graphs are likely near the floor (Actor) or noisy (Squirrel).
3. LAGC with few labels is well below K0 on Cora and Citeseer. In development (seed 90, 5 labels per class) it gave 44.5% at 2%.
4. d = 64 lies within the noise of d = 32 and d = 128.

## Amendments
(none yet)
