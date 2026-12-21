# Stage 12 — confirmatory evaluation of LAMC (M11)

Pre-registered in `PROTOCOL.md` (commit 5045df9) before any evaluation run. Fresh seeds 110–119.

- `method.py` — LAMC (rebuilt Stage 11 method + Cholesky-QR speed fix, `fast_orth=True`).
- `lagc_adapter.py` — LAGC with only our training labels (see report Appendix C).
- `run.py` — modes `main`, `noise`, `dsens`, `cost`; resumable; writes `results/*.jsonl` (one JSON line per run).
- `analyze.py` — all statistics; `--report DIR` writes the LaTeX tables/text used in the final report.
- `results/tables.md`, `results/summary.json` — summary.

## Result
Ahead of K0 on 9/9 informative datasets, significantly on 5 (Photo +12.1, Computers +10.4, Roman-empire +8.1, WikiCS +7.1, CS +4.8), significantly worse on none.
Pre-registered verdict: **not supported** (PubMed CI lower bound −1.15 vs −1 margin; 5 significant of 7 needed).
Memory: 4–5× less than K0 on Coauthor-CS/Physics; up to 3.9× more and 4.8× slower on graphs with few dense features.

Reproduce: `THREADS=1 python3 run.py main` (≈10 h on 2 cores), then `noise`, `dsens`, `cost`, `python3 analyze.py`.
