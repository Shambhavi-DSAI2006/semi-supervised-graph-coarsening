# Semi-Supervised Graph Coarsening

Research project on **graph coarsening when only a few node labels are available**, for scalable GNN training.

## Motivation

Graph coarsening shrinks a large graph into a smaller one, so a GNN can be trained on the small graph and applied to the original. Label-aware methods such as **SGBGC** (Xia et al., AAAI-25) use node labels to decide which nodes to merge, and report strong accuracy at high compression.

Our reproduction (Stage 1) shows these results rest on a **label-rich setting**: coarsening uses the labels of 80% of the nodes (the training and validation sets), and nodes in regions with no known label are discarded from the coarse graph.

Real graphs are usually labelled sparsely; standard semi-supervised benchmarks give only around 20 labels per class. This project asks how to coarsen well in that regime: using the few labels that exist without discarding the structure and features of unlabelled nodes.

## Roadmap

| Stage | Goal | Status |
|---|---|---|
| 1. Reproduce | Reproduce SGBGC's main results with the authors' code | Done: [reproduction/](reproduction/) |
| 2. Diagnose | Measure how label-aware coarsening behaves as labels become scarce | Done: **pivot** - [`stage2/`](stage2/) |
| 3. Headroom | Measure how much labels could add to coarsening at strong compression and on heterophilous graphs | Done: weak target (one cell) - [`stage3/`](stage3/) |
| 4. Label separation | Test one method component: never merge training nodes of different classes | Done: **go**, modest evidence - [`stage4/`](stage4/) |
| 5. General wrapper | Test label protection as a plug-in for any coarsening method | Done: **inconclusive, not general** - [`stage5/`](stage5/) |
| 6. Label-guided k-means | Test whether few labels improve feature k-means coarsening | Done: **inconclusive** (helps PubMed only) - [`stage6/`](stage6/) |
| 7. Baseline gap | Compare with condensation (CGC) at 1-20 labels per class on 8 graphs | Done: **stop** at equal size; exploratory size advantage - [`stage7/`](stage7/) |
| 8. LAC method | General few-label coarsening method, pre-registered on 9 graphs | Done: **inconclusive** (5 of 8, 6 needed) - [`stage8/`](stage8/) |
| 9. Heterophily variant | Label-propagation variant (CPC) for heterophilous graphs | Done: exploratory, no gain, dropped - [`stage9/`](stage9/) |
| 10. Homophilous test | Does LAC's gain hold on homophilous graphs at 0.5-2%? | Done: **not supported** (Cora -5.3, Citeseer -3.0; cause: anchor collapse) - [`stage10/`](stage10/) |
| 11. M11 / LAMC | One method for every graph type: four views, label-chosen weights, full-budget anchors | Done: **not supported, narrowly** (ahead on 9/9, significant on 6, 7 needed) - [`stage11/`](stage11/) |
| 12. Confirmation | Fresh seeds, 12 graphs, LAGC, noise, cost, embedding size | Done: **not supported** (ahead on 9/9, significant on 5, worse on none) - [`stage12/`](stage12/) |
| Final report | Method, theory, all results | [`report/Team08_Final_Report.pdf`](report/Team08_Final_Report.pdf) |

## Stage 1 at a glance

SGBGC's results reproduce on Cora, Citeseer and Co-CS, but only with the code's default of 60 training epochs rather than the 200 stated in the paper. Full results, deviations and instructions: [reproduction/README.md](reproduction/README.md).

## Stage 2 at a glance

Pre-registered test on Cora and Citeseer at 5-20 labels per class. SGBGC's collapse under label scarcity comes from discarding unlabelled nodes; keeping them recovers 4-7 points. But once nothing is discarded, label-aware coarsening is no better than label-free coarsening (Loukas/SCAL) with the same training, so the pre-registered rule says **pivot**: the project needs a different angle on semi-supervised coarsening. Details and candidate directions: [`stage2/README.md`](stage2/README.md).

## Stage 3 at a glance

Pre-registered headroom test on Cora, Citeseer, Roman-empire and Amazon-ratings at 10%, 5% and 2% of nodes with 20 labels per class. Even with many labels, granular-ball coarsening beat label-free coarsening by 3+ points in only one setting (Cora at 2%), with weak evidence; the heterophilous graphs were too hard for the base GCN to be informative. An exploratory hint: at strong compression, keeping the few labelled nodes apart may matter more than having many labels. Details: [`stage3/README.md`](stage3/README.md).

## Stage 4 at a glance

Pre-registered test of one semi-supervised rule added to Loukas/SCAL coarsening: never let a super-node contain training nodes of more than one class. On new seeds and splits it passed the rule on Cora (+3.0 points on average) and PubMed (+2.0, narrowly), not on Citeseer; the largest, robust effect is Cora at 2% of nodes (+6 points). The rule costs budget elsewhere and can hurt when that cost is high, which points to the next design step. Details: [`stage4/README.md`](stage4/README.md).

## Stage 5 at a glance

Pre-registered test of a general "label protection" wrapper (split super-nodes that mix training labels, then rebalance to the same size) on three different coarsening methods. It is not general: it helps a weak structural coarsener (GB-struct, +3 to +4 points), barely changes Loukas, and hurts feature k-means (-2 points on Cora). Exploratory: plain k-means on smoothed features was the most accurate of the three base methods at every compression level. Details: [`stage5/README.md`](stage5/README.md).

## Stage 6 at a glance

Pre-registered test of label guidance for feature k-means coarsening. Label-propagation features helped on PubMed (+2.0 points, matching the full graph at 1-2% of nodes) but not clearly on Cora or Citeseer. A literature check during this stage found closely related published methods (LAGC, CGC, Bonsai), which are now required baselines. Details: [`stage6/README.md`](stage6/README.md).

## Stage 8 at a glance

LAC, a general few-label coarsening method, was frozen on development seeds and tested on 9 graphs (sparse, dense, heterophilous), 1/5/20 labels per class, 10 fresh seeds. It has six parts: SVD features, neighbour-based edge weights, separate scales chosen by the labels, seeded k-means anchors, and sparsified super-edges. It beats the best label-free method (feature k-means) clearly on 5 of 8 informative graphs (+2.5 to +16 points, all dense or heterophilous) and is level on citation graphs. The pre-registered rule needed 6 of 8, so the outcome is **inconclusive**. It is weaker under label noise. Details: [`stage8/README.md`](stage8/README.md).

## Stages 9-11 at a glance

Stage 9 tried a label-propagation variant for heterophilous graphs; it gave no gain over LAC and was dropped. Stage 10 tested LAC on homophilous graphs at 0.5-2% of nodes and found it worse than label-free k-means on Cora (-5.3) and Citeseer (-3.0), because its anchor rule collapses to one training example per class when the budget is small (Proposition 3 in the report). Stage 11 built M11 (named LAMC in the report): four feature views computed without forming the dense smoothed matrix, view weights chosen by a leave-one-out test on the labels, and anchors that keep every labelled node in use. It was ahead of the label-free baseline on all 9 informative graphs, significantly on 6; the rule needed 7. The raw result files of Stages 10-11 were lost with a replaced workspace; their code was rebuilt in `stage10/` and `stage11/` and checked against the recorded numbers, and Stage 12 repeats the evaluation on fresh seeds.

## Method names

The final report uses descriptive names; the stage folders and raw result files keep the working labels.

| Report name | Working label | What it is |
|---|---|---|
| **LAMC** (Label-Anchored Multi-View Coarsening) | M11 (the Stage 11 method) | Our final method |
| **AnchorKM** | LAC | Our first method (Stage 8): label-anchored k-means on compressed features |
| **SmoothKM** | K0 | Label-free baseline: k-means on PCA-64 of smoothed features |
| **SmoothKM+LP** | K2 | SmoothKM with label propagation added to the features |

## Stage 12 and final result

Pre-registered confirmation of LAMC on fresh seeds (110-119), 12 graphs, 7,200 training runs, against K0, K2, SGBGC, Loukas, LAC, CGC and LAGC. LAMC is ahead of the best label-free method on all 9 informative graphs and significantly worse on none; gains are significant on Amazon-Photo (+12.1), Amazon-Computers (+10.4), Roman-empire (+8.1), WikiCS (+7.1) and Coauthor-CS (+4.8), and small on citation graphs. The pre-registered rule judged the hypothesis **not supported** (PubMed's interval reached -1.15 against a -1 margin; 5 significant gains of 7 needed). LAMC uses 4-5x less memory than the baseline on the large wide-feature graphs but is up to 4.8x slower on graphs with few dense features. Details: [`stage12/README.md`](stage12/README.md); full write-up: [`report/`](report/).

## Stage 2b at a glance

Stage 2's finding (keeping unlabelled nodes improves SGBGC: Cora +7.2, Citeseer +4.2) was repeated on five graphs the SGBGC paper never used. It does **not** generalise: on Amazon-Photo, Amazon-Computers, WikiCS and Roman-empire, keeping the nodes *hurts* by 6-19 points. SGBGC's distance-only grouping breaks on dense and heterophilous graphs, while SGBGC as released (labelled nodes only) is a strong baseline. Details: [`stage2b/README.md`](stage2b/README.md).

## Stage 7 at a glance

Pre-registered comparison with CGC (WWW 2025, official code, tuned) on 8 graphs (citation, co-author, co-purchase, heterophilous) at 1, 5 and 20 labels per class. When both small graphs have as many nodes as there are labels, CGC is as good or better on 6 of 8 graphs and 2.5x faster, so the rule says **stop** for that question. Exploratory: CGC cannot build more nodes than labels, and at 2% of nodes our label-guided k-means matches the full graph at 1 label per class on six graphs and beats CGC's largest graph by 7-27 points on three; it fails on heterophilous Roman-empire. Details: [`stage7/README.md`](stage7/README.md).

## Repository layout

- **reproduction/**: Stage 1, the SGBGC reproduction (scripts, raw results, tables, figures)
- **stage2/**: Stage 2, the label-scarcity test (protocol, log, code, results)
- **stage3/**: Stage 3, the headroom test (protocol, log, code, results)
- **stage4/**: Stage 4, the label-separation test (protocol, log, code, results)
- **stage5/**: Stage 5, the general label-protection wrapper test (protocol, log, code, results)
- **stage6/**: Stage 6, the label-guided k-means test (protocol, log, code, results)
- **stage8/**: Stage 8, the LAC method and its evaluation
- **stage2b/**: Stage 2b, the keep-unlabelled test on five datasets not in the SGBGC paper
- **stage7/**: Stage 7, the comparison with condensation (CGC) at very few labels (protocol, log, code, results)
- **stage9/**: Stage 9, the label-propagation variant for heterophily (exploratory)
- **stage10/**, **stage11/**: rebuilt code of the homophilous test and of M11/LAMC (raw results lost; see above)
- **stage12/**: Stage 12, LAMC (`method.py`), the LAGC adapter, the pre-registered protocol, log, code and all raw results
- **report/**: the final report (PDF and LaTeX source)
- **presentation/**: the final presentation (PowerPoint, PDF, and the script that builds it)

## Key references

- Xia et al., *Graph Coarsening via Supervised Granular-Ball for Scalable Graph Neural Network Training*, AAAI-25. Code: [mxjun17/GBNC](https://github.com/mxjun17/GBNC)
- Xia et al., *Efficient and Adaptive Graph Coarsening via Granular-ball Computing* (GBGC, unsupervised), [arXiv:2506.19224](https://arxiv.org/abs/2506.19224), 2025
- Huang et al., *Scaling Up Graph Neural Networks via Graph Coarsening*, KDD 2021
- Kumar et al., *Optimization Framework for Semi-supervised Attributed Graph Coarsening* (LAGC), UAI 2024
- Gao et al., *Rethinking and Accelerating Graph Condensation* (CGC), WWW 2025

## Authors

Team 8: Shambhavi Srivastava ([@Shambhavi-DSAI2006](https://github.com/Shambhavi-DSAI2006)) and Emmanuel Siyauya. Supervisor: Manoj Kumar, IIT Madras Zanzibar Campus.

## License

MIT for the code in this repository. Third-party code fetched by the scripts remains under its authors' terms.
