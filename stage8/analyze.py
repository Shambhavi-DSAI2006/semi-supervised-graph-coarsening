"""Stage 8 analysis (PROTOCOL.md). From stage8/: python analyze.py"""
import json, os, sys
from collections import defaultdict
import numpy as np
from scipy import stats
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from run import DATASETS, S2b, C

NAME = {"cora": "Cora", "citeseer": "Citeseer", "pubmed": "PubMed", "cs": "Coauthor-CS", "photo": "Amazon-Photo", "computers": "Amazon-Computers",
        "wikics": "WikiCS", "roman_empire": "Roman-empire", "amazon_ratings": "Amazon-ratings"}


def read(f):
    p = os.path.join("results", f)
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def table(R):
    acc = defaultdict(dict); cost = defaultdict(list)
    for r in R:
        if "error" in r: continue
        acc[(r["dataset"], r["k"], r["method"], r["gnn"], r.get("noise"))][r["seed"]] = 100 * r["test"]
        # Amendment 1: K0/K2 reuse a cached embedding within a seed; only K0's first run per seed (1 label/class, GCN)
        # carries its full cost. K2's cost cannot be separated (it always reuses K0's embedding).
        if r["method"] == "K0" and not (r["k"] == 1 and r["gnn"] == "gcn"): continue
        if r["method"] == "K2": continue
        cost[(r["dataset"], r["method"])].append(r)
    return acc, cost


def ci(v):
    v = np.asarray(v, float)
    return (float(v.mean()), float(stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v)))) if len(v) > 1 else (float("nan"), float("nan"))


def paired(acc, ds, a, b, ks, gnns, nz=None, a_nz=None, b_nz=None):
    cells = [(k, g) for k in ks for g in gnns]
    keys_a = [(ds, k, a, g, a_nz if a_nz is not None else nz) for k, g in cells]
    keys_b = [(ds, k, b, g, b_nz if b_nz is not None else nz) for k, g in cells]
    if not all(acc.get(x) for x in keys_a + keys_b): return []
    seeds = set.intersection(*[set(acc[x]) for x in keys_a + keys_b])
    return [np.mean([acc[x][s] - acc[y][s] for x, y in zip(keys_a, keys_b)]) for s in sorted(seeds)]


R = read("main.jsonl"); acc, cost = table(R)
P = ["# Stage 8 results\n", f"Main runs: {len(R)}; errors: {sum('error' in r for r in R)}.\n"]
DS = [d for d in DATASETS if acc.get((d, 20, "full", "gcn", None))]
maj = {}
for d in DS:
    base = S2b.load(d); seeds = sorted(acc[(d, 20, "full", "gcn", None)])
    maj[d] = np.mean([100 * float(np.bincount(C.random_split(base, s).y[C.random_split(base, s).test_mask].numpy()).max()) / 1000 for s in seeds])
P.append("## Decision (gain = LAC − K0, mean over 5 and 20 labels/class and GCN + SAGE)\n")
P.append("| Dataset | seeds | Gain | 95% CI | Full graph best (20/class) | Majority | Informative |")
P.append("|---|---|---|---|---|---|---|")
res = {}
for d in DS:
    g = paired(acc, d, "LAC", "K0", [5, 20], ["gcn", "sage"]); m, h = ci(g)
    fb = max(np.mean(list(acc[(d, 20, "full", x, None)].values())) for x in ("gcn", "sage"))
    inf = fb - maj[d] >= 5; res[d] = (m, h, inf)
    P.append(f"| {NAME[d]} | {len(g)} | {m:+.2f} | ±{h:.2f} | {fb:.1f} | {maj[d]:.1f} | {'yes' if inf else 'no'} |")
inf = [d for d in DS if res[d][2]]
win = sum(res[d][0] - res[d][1] > 0 for d in inf); bad = sum(res[d][0] + res[d][1] < -2 for d in inf); nonpos = sum(res[d][0] <= 0 for d in inf)
med = lambda m, f: np.median([np.median([f(r) for r in cost[(d, m)]]) for d in DS if cost[(d, m)]])
t_ratio = med("LAC", lambda r: r["coarsen_seconds"]) / med("K0", lambda r: r["coarsen_seconds"])
m_lac, m_k0 = med("LAC", lambda r: r["coarsen_mb"]), med("K0", lambda r: r["coarsen_mb"])
go = win >= np.ceil(2 * len(inf) / 3) and bad == 0 and t_ratio <= 2 and m_lac <= m_k0
verdict = "GO" if go else ("STOP" if nonpos >= len(inf) / 2 else "INCONCLUSIVE")
P.append(f"\nInformative: {len(inf)}. CI > 0: {win} (need ≥ {int(np.ceil(2 * len(inf) / 3))}). CI below −2: {bad}. Mean ≤ 0: {nonpos}. "
         f"Median coarsening time LAC/K0: {t_ratio:.2f} (need ≤ 2). Median peak memory: LAC {m_lac:.0f} MB vs K0 {m_k0:.0f} MB.\n\n**Outcome: {verdict}**" + ("" if len(DS) == 9 else f" (provisional, {len(DS)} datasets)") + "\n")

P.append("## Accuracy (test %, mean over 10 seeds)\n")
cols = [("full", "gcn"), ("full", "sage"), ("K0", "gcn"), ("K0", "sage"), ("LAC", "gcn"), ("LAC", "sage"), ("K2", "gcn"), ("loukas", "gcn"), ("sgbgc", "gcn"), ("CGC", "gcn")]
P.append("| Dataset | Labels/class | " + " | ".join(f"{m} {g.upper()}" for m, g in cols) + " |")
P.append("|---|---|" + "---|" * len(cols))
for d in DS:
    for k in [1, 5, 20]:
        row = []
        for m, g in cols:
            v = list(acc.get((d, k, m, g, None), {}).values())
            row.append(f"{np.mean(v):.1f}" if v else "–")
        P.append(f"| {NAME[d]} | {k} | " + " | ".join(row) + " |")
P.append("\n## LAC vs other methods (GCN, paired gain, mean of 5 and 20 labels/class)\n")
P.append("| Dataset | vs K0 | vs Loukas | vs SGBGC | vs K2 | vs full graph | 1 label/class: vs K0 (GCN+SAGE) |")
P.append("|---|---|---|---|---|---|---|")
for d in DS:
    cells = []
    for b, gn in (("K0", ["gcn"]), ("loukas", ["gcn"]), ("sgbgc", ["gcn"]), ("K2", ["gcn"]), ("full", ["gcn"])):
        m, h = ci(paired(acc, d, "LAC", b, [5, 20], gn)); cells.append(f"{m:+.1f} ± {h:.1f}")
    m, h = ci(paired(acc, d, "LAC", "K0", [1], ["gcn", "sage"])); cells.append(f"{m:+.1f} ± {h:.1f}")
    P.append(f"| {NAME[d]} | " + " | ".join(cells) + " |")
P.append("\n## Cost (median over runs): coarsening seconds · peak extra MB\n")
P.append("K0: first run per seed only (full from-scratch cost; Amendment 1). K2 shares K0's embedding, so its cost is not shown.\n")
P.append("| Dataset | LAC | K0 | Loukas | SGBGC | CGC |")
P.append("|---|---|---|---|---|---|")
for d in DS:
    cells = []
    for m in ("LAC", "K0", "loukas", "sgbgc", "CGC"):
        rs = cost[(d, m)]
        cells.append(f"{np.median([r['coarsen_seconds'] for r in rs]):.2f} s · {np.median([r['coarsen_mb'] for r in rs]):.0f} MB" if rs else "–")
    P.append(f"| {NAME[d]} | " + " | ".join(cells) + " |")

N = read("noise.jsonl")
if N:
    na, _ = table(N)
    P.append("\n## Noise robustness (20 labels/class; drop = clean − noisy, mean over GCN and SAGE)\n")
    P.append("| Dataset | Noise | Full drop | K0 drop | LAC drop | LAC drop − K0 drop |")
    P.append("|---|---|---|---|---|---|")
    for d in ["cora", "photo", "wikics", "roman_empire"]:
        for nz in ["label", "edge"]:
            drops = {}
            for m in ("full", "K0", "LAC"):
                v = []
                for g in ("gcn", "sage"):
                    c, n_ = acc.get((d, 20, m, g, None), {}), na.get((d, 20, m, g, nz), {})
                    v += [c[s] - n_[s] for s in set(c) & set(n_)]
                drops[m] = v
            if not drops["LAC"]: continue
            dd = paired_drop = None
            x = []
            for g in ("gcn", "sage"):
                c1, n1, c2, n2 = acc[(d, 20, "LAC", g, None)], na[(d, 20, "LAC", g, nz)], acc[(d, 20, "K0", g, None)], na[(d, 20, "K0", g, nz)]
                x += [(c1[s] - n1[s]) - (c2[s] - n2[s]) for s in set(c1) & set(n1) & set(c2) & set(n2)]
            m, h = ci(x)
            P.append(f"| {NAME[d]} | {nz} | {np.mean(drops['full']):.1f} | {np.mean(drops['K0']):.1f} | {np.mean(drops['LAC']):.1f} | {m:+.1f} ± {h:.1f} |")
A_ = read("ablation.jsonl")
if A_:
    aa, _ = table(A_)
    P.append("\n## Ablations (5 labels/class; LAC variant − LAC, mean over GCN and SAGE)\n")
    P.append("| Dataset | no reweighting | no anchors | no sparsification | equal weights | + eigenspace block |")
    P.append("|---|---|---|---|---|---|")
    for d in ["cora", "photo", "roman_empire"]:
        cells = []
        for m in ("LAC-noreweight", "LAC-noanchors", "LAC-nosparsify", "LAC-equalw", "LAC+eig"):
            x = []
            for g in ("gcn", "sage"):
                a1, b1 = aa.get((d, 5, m, g, None), {}), acc.get((d, 5, "LAC", g, None), {})
                x += [a1[s] - b1[s] for s in set(a1) & set(b1)]
            mm, hh = ci(x) if len(x) > 1 else (float("nan"), float("nan"))
            cells.append(f"{mm:+.1f} ± {hh:.1f}")
        P.append(f"| {NAME[d]} | " + " | ".join(cells) + " |")
open("results/tables.md", "w").write("\n".join(P) + "\n"); print("\n".join(P))
