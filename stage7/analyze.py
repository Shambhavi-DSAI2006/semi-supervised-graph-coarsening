"""Stage 7 analysis (PROTOCOL.md): decision rule, tables, costs. From stage7/:  python analyze.py"""
import json, os, sys
from collections import defaultdict

import numpy as np
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATASETS, NAME  # noqa: E402

R = [json.loads(l) for l in open("results/results.jsonl")]
R = [r for r in R if r["phase"] == "main" and "error" not in r]
ERR = [json.loads(l) for l in open("results/results.jsonl") if '"error"' in l]

acc = defaultdict(dict)          # (ds, k, method, gnn) -> {seed: test}
cost = defaultdict(list)
for r in R:
    acc[(r["dataset"], r["k"], r["method"], r["gnn"])][r["seed"]] = 100 * r["test"]
    cost[(r["dataset"], r["method"], r["gnn"])].append(r)
DS = [d for d in DATASETS if (d, 1, "K2@M", "gcn") in acc]
KS = [1, 5, 20]
GCN_METHODS = ["full", "K2@M", "K0@M", "CGC-tuned", "CGC-default", "K2@F", "K0@F", "loukas@F", "sgbgc_keep@F"]
LABEL = {"full": "Full graph", "K2@M": "K2 @M", "K0@M": "K0 @M", "CGC-tuned": "CGC-tuned @M",
         "CGC-default": "CGC-default @M", "K2@F": "K2 @F", "K0@F": "K0 @F", "loukas@F": "Loukas @F",
         "sgbgc_keep@F": "SGBGC-keep @F"}


def ci(v):
    v = np.asarray(v, float)
    if len(v) < 2:
        return float(v.mean()), float("nan")
    return float(v.mean()), float(stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v)))


def paired(ds, a, b, ks, gnn="gcn"):
    """Per-seed difference a - b averaged over budgets ks (seeds present in all)."""
    seeds = set.intersection(*[set(acc[(ds, k, m, gnn)]) for k in ks for m in (a, b)])
    return [np.mean([acc[(ds, k, a, gnn)][s] - acc[(ds, k, b, gnn)][s] for k in ks]) for s in sorted(seeds)]


out = []
P = out.append
P("# Stage 7 results\n")
P(f"Datasets with results: {', '.join(NAME[d] for d in DS)}. Runs with errors: {len(ERR)}.\n")

# ---------------------------------------------------------------- decision
P("## Decision rule (K2 − CGC-tuned at size M, GCN, mean of 1 and 5 labels per class)\n")
P("| Dataset | seeds | gain | 95% CI | meets ≥1 & CI>0 | CI entirely below −2 | mean ≤ 0 |")
P("|---|---|---|---|---|---|---|")
wins = below = nonpos = 0
for ds in DS:
    d = paired(ds, "K2@M", "CGC-tuned", [1, 5])
    m, h = ci(d)
    w = m >= 1 and m - h > 0
    b = m + h < -2
    wins += w; below += b; nonpos += m <= 0
    P(f"| {NAME[ds]} | {len(d)} | {m:+.2f} | ±{h:.2f} | {'yes' if w else 'no'} | {'yes' if b else 'no'} | {'yes' if m <= 0 else 'no'} |")

# time condition: K2 coarsen + training (per-epoch x 200) vs CGC-tuned, at M, budgets 1 and 5
tk2 = [r["coarsen_seconds"] + 200 * r["train_sec_per_epoch"] for r in R
       if r["method"] == "K2@M" and r["gnn"] == "gcn" and r["k"] in (1, 5)]
tcg = [r["coarsen_seconds"] + 200 * r["train_sec_per_epoch"] for r in R
       if r["method"] == "CGC-tuned" and r["gnn"] == "gcn" and r["k"] in (1, 5)]
ratio_t = np.mean(tk2) / np.mean(tcg)
n = len(DS)
if wins >= 5 and below == 0 and ratio_t <= 2:
    verdict = "GO"
elif nonpos >= 5:
    verdict = "STOP"
else:
    verdict = "INCONCLUSIVE"
P(f"\nDatasets meeting the win condition: {wins} of {n} (need ≥ 5). Datasets with CI entirely below −2: {below} (need 0). "
  f"Datasets with mean gain ≤ 0: {nonpos} (STOP if ≥ 5). K2 time / CGC time (coarsening + 200 training epochs, averaged "
  f"over all M runs at 1 and 5 labels): {ratio_t:.2f} (need ≤ 2).\n")
P(f"**Outcome: {verdict}**" + ("" if n == 8 else f" (provisional: {n} of 8 datasets)") + "\n")

# ---------------------------------------------------------------- accuracy tables
for gnn, methods in (("gcn", GCN_METHODS), ("sage", ["full", "K2@M", "CGC-tuned"])):
    P(f"## Test accuracy, {gnn.upper() if gnn == 'gcn' else 'GraphSAGE'} (mean ± sd over seeds)\n")
    P("| Dataset | labels/class | " + " | ".join(LABEL[m] for m in methods) + " |")
    P("|---|---|" + "---|" * len(methods))
    for ds in DS:
        for k in KS:
            cells = []
            means = {m: np.mean(list(acc[(ds, k, m, gnn)].values())) for m in methods if acc[(ds, k, m, gnn)]}
            best = max((v for m, v in means.items() if m != "full"), default=None)
            for m in methods:
                v = list(acc[(ds, k, m, gnn)].values())
                if not v:
                    cells.append("–"); continue
                s = f"{np.mean(v):.1f} ± {np.std(v, ddof=1) if len(v) > 1 else 0:.1f}"
                cells.append(f"**{s}**" if m != "full" and means[m] == best else s)
            P(f"| {NAME[ds]} | {k} | " + " | ".join(cells) + " |")
    P("")

# ---------------------------------------------------------------- average ranks
P("## Average rank among the size-M methods (GCN; 1 = best; ties share the mean rank)\n")
MM = ["K2@M", "K0@M", "CGC-tuned", "CGC-default"]
P("| labels/class | " + " | ".join(LABEL[m] for m in MM) + " |")
P("|---|" + "---|" * len(MM))
for k in KS:
    ranks = defaultdict(list)
    for ds in DS:
        means = [np.mean(list(acc[(ds, k, m, "gcn")].values())) for m in MM]
        for m, rk in zip(MM, stats.rankdata([-v for v in means])):
            ranks[m].append(rk)
    P(f"| {k} | " + " | ".join(f"{np.mean(ranks[m]):.2f}" for m in MM) + " |")
P("")

# ---------------------------------------------------------------- secondary contrasts
P("## Secondary contrasts (paired per seed, 95% CI; GCN)\n")
P("| Dataset | labels/class | K2−CGC-tuned @M | K2−K0 @M | CGC-tuned − CGC-default | K2@F − CGC-tuned@M | K2@F − full |")
P("|---|---|---|---|---|---|---|")
for ds in DS:
    for k in KS:
        cs = []
        for a, b in (("K2@M", "CGC-tuned"), ("K2@M", "K0@M"), ("CGC-tuned", "CGC-default"),
                     ("K2@F", "CGC-tuned"), ("K2@F", "full")):
            m, h = ci(paired(ds, a, b, [k]))
            cs.append(f"{m:+.1f} ± {h:.1f}")
        P(f"| {NAME[ds]} | {k} | " + " | ".join(cs) + " |")
P("")

# ---------------------------------------------------------------- costs
P("## Cost (GCN runs; medians over seeds and budgets)\n")
P("Coarsening/condensation time (s), extra peak memory during coarsening (MB), training time per epoch on the small graph (ms), small-graph nodes / edges (median).\n")
CM = ["full", "K2@M", "CGC-tuned", "K2@F", "K0@F", "loukas@F", "sgbgc_keep@F"]
P("| Dataset | " + " | ".join(LABEL[m] for m in CM) + " |")
P("|---|" + "---|" * len(CM))
for ds in DS:
    cells = []
    for m in CM:
        rs = cost[(ds, m, "gcn")]
        if not rs:
            cells.append("–"); continue
        med = lambda f: float(np.median([f(r) for r in rs]))
        cells.append(f"{med(lambda r: r['coarsen_seconds']):.2f} s · {med(lambda r: r['coarsen_mb']):.0f} MB · "
                     f"{1000 * med(lambda r: r['train_sec_per_epoch']):.1f} ms · {med(lambda r: r['nodes']):.0f}/{med(lambda r: r['edges']):.0f}")
    P(f"| {NAME[ds]} | " + " | ".join(cells) + " |")
P("")
P("## Settings a user must choose\n")
P("| Method | Settings |")
P("|---|---|")
P("| K2 / K0 | size only (embedding dimension 64, propagation 0.9 × 10 steps fixed for all datasets) |")
P("| CGC | size (≤ number of labels), alpha, adj_T, tau, aug_ratio, plus its trainer's dropout/epochs; tuned per dataset and ratio in its paper |")
P("| Loukas | size, neighbourhood type, K |")
P("| SGBGC-keep | size (purity threshold fixed at 1) |")
P("")
if ERR:
    P("## Errors\n")
    for e in ERR:
        P(f"- {e['phase']} {e['dataset']} s{e['seed']} k{e['k']} {e['method']} {e['gnn']} {e['trainer']}: {e['error']}")

open("results/tables.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
