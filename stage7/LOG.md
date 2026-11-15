# Stage 7 research log

## 2026-11-14 — setup, before the protocol

- Cloned CGC's official code at commit 08ff04dc0d23110ff53445438f30bcff887e7c31 (github.com/XYGaoG/CGC) and ran it unchanged on Cora at its published ratio 0.026: 82.2 (paper: 82.3 ± 1.3).
- Wrote `cgc_adapter.py`, which repeats `main.py`'s call sequence on our data objects. Same Cora run with CGC's trainer: 81.7 / 82.7 / 82.2, so it matches. With the Stage 2–6 trainer: 80.7, so CGC needs its own trainer as an option.
- Size limit confirmed by dry run (Cora, seed 99, random split):
  - 1 label/class at rate 1: 7 nodes, 0 edges;
  - 5/class: 35 nodes, 10 edges;
  - 20/class: 140 nodes, 48 edges;
  - rate 2 crashes in all three, because the per-class clustering cannot ask for more centres than there are training nodes.
- Read CGC's code: condensed nodes are built only from training nodes, and the augmentation step resamples training nodes with 1-hop features. Hyperparameters (alpha, adj_T, tau, aug_ratio, dropout, epochs) are set per dataset and ratio in `scr/para.py`.
- Timing per full-graph evaluation (2 CPUs):

  | Dataset | Time |
  |---|---|
  | Cora | 6 ms |
  | Citeseer | 14 ms |
  | PubMed | 26 ms |
  | Coauthor-CS | 168 ms |
  | Amazon-Photo | 59 ms |
  | Amazon-Computers | 155 ms |
  | Roman-empire | 24 ms |
  | Amazon-ratings | 49 ms |
  | Coauthor-Physics | 401 ms |

  Physics is dropped and the two Amazon co-purchase graphs are added (fetched from shchur/gnn-benchmark, as Coauthor-CS was in Stage 1).
- PubMed timing (5 labels/class): K2 coarsening to 1% 1.7 s; CGC condensation 0.6 s; trainer S 6.6 s; CGC's trainer with per-epoch evaluation 126 s. So trainer C checks validation every 10 epochs.
- Bonsai: like CGC, it builds the condensed graph from training-set computation trees. Official code not located yet; optional.

## 2026-11-14 — development run (seed 99) and Amendment 1

- `run.py` was written and run on seed 99 at 5 labels/class (validation only), across all 8 datasets; all 12 methods ran without errors.
- Too slow (Coauthor-CS ≈ 45 s per run), which led to Amendment 1:
  - sparse GNN implementation, checked against PyG to 2·10⁻⁶;
  - validation checked every 5 epochs for trainer S;
  - the label-free embedding is cached, with its cost charged to every run.
- K0/K2 coarsening on Coauthor-CS takes ≈ 20 s, mostly the PCA of Ŝ²X with 6,805 dense columns; CGC takes ≈ 5 s there. Recorded as a known cost.

## 2026-11-14/15 — main run and outcome

- 3,168 runs (288 tuning + 2,880 main), 0 errors.
  - Cora to PubMed (first half) ran in one process.
  - The rest ran as two parallel single-thread workers on disjoint datasets, and Amazon-Photo was split by seeds 40–44 / 45–49. The runner is resumable, so no run was repeated or lost (all 3,168 lines parse; keys unique).
  - The parallel workers share 2 CPUs, so the absolute times for Amazon-Computers, Roman-empire, Amazon-ratings, Amazon-Photo and late PubMed/CS are inflated for every method alike.
- **Outcome under the pre-registered rule: STOP.** Gain K2 − CGC-tuned at size M is ≤ 0 on 6 of 8 datasets; no dataset meets the win condition; 3 datasets lose by more than 2 points with CI entirely below −2; time ratio 2.54.
- What surprised me:
  - CGC-tuned is strong at 1 label per class on citation graphs and CS, where I predicted it would fail.
  - With only C super-nodes, k-means cannot isolate classes, and CGC's one-node-per-label design is exactly right at that size.
  - The few-label weakness of condensation is not accuracy at equal size. It is that it **cannot grow**: at 2% of nodes, K2 beats CGC's largest graph by 7–27 points on Cora (1 label/class), Amazon-Photo and Amazon-Computers, and matches the full graph at 1 label/class on six graphs.
  - CGC also breaks on the Amazon co-purchase graphs.
- These last points are exploratory (same seeds). The honest framing for Stage 8: compare at equal *training cost* or memory, not equal node count, on fresh seeds. Two things K2 lacks for generality:
  - robustness to heterophily (Roman-empire: label propagation hurts by 6–9 points);
  - a cheaper embedding on wide-feature graphs (CS).
