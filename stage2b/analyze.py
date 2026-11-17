"""Stage 2b analysis (PROTOCOL.md). From stage2b/:  python analyze.py"""
import json, os, sys
from collections import defaultdict

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "stage7"))
sys.path.insert(0, HERE)
import common as C                       # noqa: E402
from run import load, DATASETS           # noqa: E402

NAME = {"photo": "Amazon-Photo", "computers": "Amazon-Computers", "wikics": "WikiCS",
        "roman_empire": "Roman-empire", "amazon_ratings": "Amazon-ratings"}
R = [json.loads(l) for l in open("results/results.jsonl")]
ERR = [r for r in R if "error" in r]
R = [r for r in R if "error" not in r]
acc = defaultdict(dict)                  # (ds, budget, method, ratio) -> {seed: acc}
kept = defaultdict(list)
for r in R:
    acc[(r["dataset"], r["budget"], r["method"], r["ratio"])][r["seed"]] = 100 * r["test"]
    kept[(r["dataset"], r["budget"], r["method"], r["ratio"])].append((r["super_nodes"], r["nodes_kept"]))
DS = [d for d in DATASETS if any(k[0] == d for k in acc)]
LOW, RATIOS = ["5pc", "20pc"], [0.3, 0.1]
BL = {"5pc": "5 / class", "20pc": "20 / class", "10pct": "10%", "pool": "whole pool"}


def ci(v):
    v = np.asarray(v, float)
    return float(v.mean()), float(stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 1 else float("nan")


def majority(ds, seeds):
    base = load(ds)
    out = []
    for s in seeds:
        d = C.random_split(base, s)
        y = d.y[d.test_mask]
        out.append(100 * float(np.bincount(y.numpy()).max()) / len(y))
    return float(np.mean(out))


P = []
P.append("# Stage 2b results\n")
P.append(f"Runs with errors: {len(ERR)}.\n")
P.append("## Decision (gap = SGBGC-keep − SGBGC, mean over 5 and 20 labels/class and both sizes)\n")
P.append("| Dataset | seeds | Gap | 95% CI | Full graph, 20/class | Majority guess | Informative? | H1 |")
P.append("|---|---|---|---|---|---|---|---|")
verdicts = {}
for ds in DS:
    seeds = sorted(set.intersection(*[set(acc[(ds, b, m, r)]) for b in LOW for r in RATIOS for m in ("sgbgc", "sgbgc_keep")]))
    gaps = [np.mean([acc[(ds, b, "sgbgc_keep", r)][s] - acc[(ds, b, "sgbgc", r)][s] for b in LOW for r in RATIOS]) for s in seeds]
    m, h = ci(gaps)
    full20 = np.mean([acc[(ds, "20pc", "full", None)][s] for s in seeds])
    maj = majority(ds, seeds)
    informative = full20 - maj >= 5
    v = "supported" if m >= 2 else ("refuted" if m <= 1 else "unclear")
    verdicts[ds] = (v, informative)
    P.append(f"| {NAME[ds]} | {len(seeds)} | {m:+.2f} | ±{h:.2f} | {full20:.1f} | {maj:.1f} | {'yes' if informative else 'no'} | {v} |")
inf = [d for d in DS if verdicts[d][1]]
sup = sum(verdicts[d][0] == "supported" for d in inf)
ref = sum(verdicts[d][0] == "refuted" for d in inf)
if inf and sup >= len(inf) - 1:
    overall = "GENERALISES"
elif inf and ref >= len(inf) / 2:
    overall = "DOES NOT GENERALISE"
else:
    overall = "MIXED"
P.append(f"\nInformative datasets: {len(inf)}; supported {sup}, refuted {ref}. **Overall: {overall}**"
         + ("" if len(DS) == 5 else f" (provisional: {len(DS)} of 5 datasets)") + "\n")

P.append("## Accuracy per setting (test %, mean ± sd over seeds)\n")
P.append("| Dataset | Labels | Keep | Full graph | SGBGC | SGBGC-keep | Gap | SGBGC nodes kept | Super-nodes (SGBGC / keep) |")
P.append("|---|---|---|---|---|---|---|---|---|")
for ds in DS:
    for b in ["5pc", "20pc", "10pct", "pool"]:
        f = list(acc[(ds, b, "full", None)].values())
        if not f:
            continue
        for r in RATIOS:
            a, k = acc[(ds, b, "sgbgc", r)], acc[(ds, b, "sgbgc_keep", r)]
            if not a or not k:
                continue
            common = sorted(set(a) & set(k))
            g = np.mean([k[s] - a[s] for s in common])
            sa = kept[(ds, b, "sgbgc", r)]; sk = kept[(ds, b, "sgbgc_keep", r)]
            P.append(f"| {NAME[ds]} | {BL[b]} | {int(r * 100)}% | {np.mean(f):.1f} | {np.mean(list(a.values())):.1f} ± {np.std(list(a.values()), ddof=1):.1f} | "
                     f"{np.mean(list(k.values())):.1f} ± {np.std(list(k.values()), ddof=1):.1f} | {g:+.1f} | "
                     f"{int(np.median([x[1] for x in sa]))} | {int(np.median([x[0] for x in sa]))} / {int(np.median([x[0] for x in sk]))} |")
P.append("\nTrend budgets (10%, whole pool) use 3 seeds (Amendment 1); the decision uses only 5 and 20 per class.")
if ERR:
    P.append("\n## Errors\n")
    for e in ERR:
        P.append(f"- {e['dataset']} s{e['seed']} {e['budget']} {e['method']} {e['ratio']}: {e['error']}")
open("results/tables.md", "w").write("\n".join(P) + "\n")
print("\n".join(P))
