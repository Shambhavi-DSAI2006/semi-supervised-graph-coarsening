# Stage 12 log

- 2026-12-21 07:50: workspace found replaced; stage10/stage11 code and raw results lost (never bundled to the user). Repo restored to Stage 9 from the user's stage9 bundle. stage10/run.py and stage11/method.py rebuilt from the session record (the exact edit scripts used in the original sessions).
- Check of the rebuild: on development seeds 90-92 (GCN, 1/5 labels, 2%/0.5%) the rebuilt M11 gives Cora +4.5 and Citeseer +1.4 over K0-f32, identical to the Stage 11 development disclosure (+4.5, +1.4).
- Environment: dataset downloads from raw GitHub URLs are refused here (HTTP 403); the same files were obtained with `git clone` of the source repositories (shchur/gnn-benchmark, yandex-research/heterophilous-graphs, pmernyei/wiki-cs-dataset).
- Speed fix (development seeds only): shared-basis variants S1/S2 rejected (Citeseer -1.1/-0.5 vs M11 +1.4). F1 (Cholesky-QR inside the power iterations) gives a bit-identical coarsened graph (same output on PubMed, Photo, Roman-empire) and is 15-22% faster (PubMed 6.4-6.6 s vs 8.1-8.3 s; Roman-empire 8.2-8.6 s vs 10.2-11.0 s). F2 (embedding reduced to 64 dims) lost accuracy (Cora +2.4 vs +4.5). Choice under the protocol rule: F1 -> speed_choice.json {"fast_orth": true}.
- LAGC adapter check (development seed 90, Cora, 5 labels/class): with only our training labels 44.5% (2%), 36.5% (0.5%), 53.1% (5%); with all labels (as the released script effectively uses) 79.8% at its published ratio 5%, in line with the paper, so the adapter reproduces LAGC and the drop is due to label scarcity.
- 2026-12-21 08:12: main evaluation started (seeds 110-119): heavy worker cs, physics, computers; light worker the other 9 datasets; 1 thread each; background jobs restarted when they stop (resumable).

## 21 Dec 2026 — evaluation complete
- Main: 6,480 runs, 0 errors (all planned cells). Noise: 480. d-sensitivity: 240. Cost: 373 isolated-process runs incl. one LAGC PubMed run (68 s, 4.3 GB extra).
- Workers hit their 115-min timeout several times and were restarted; the runner resumes from results/*.jsonl, so no run was repeated or skipped.
- noise + dsens ran beside the heavy main worker (after the light worker finished); cost ran alone.
- Pre-registered verdict: NOT SUPPORTED. H1 fails (PubMed CI lower bound −1.15 < −1); H2 5/9 significant (7 needed). No informative dataset significantly worse. H3 fails for K2 (4/9). H5 fails (Cora label-noise CI wide). H6 fails (LAMC heavier than K0-f32 on 8/12; within 1.5× time on 5/12).
- analyze.py text fixes after seeing results (wording only, no statistics changed): LAGC PubMed sentence (run was feasible; corrected "infeasible"), speed sentence vs SGBGC/Loukas now counted, tables wrapped to fit the page.
- Independent re-computation (separate script) of LAMC−K0, vs SGBGC, vs full and cost medians matched analyze.py.
