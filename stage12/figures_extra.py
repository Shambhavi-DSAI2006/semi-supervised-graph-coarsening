"""Extra report figures: view weights chosen by the labels, and LAMC's cost relative to SmoothKM.

Reads results/view_weights.jsonl (from viewweights.py) and results/cost.jsonl.
Usage: python3 figures_extra.py --report /path/to/report
"""
import argparse, json, os, collections
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

H = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("--report", required=True); a = ap.parse_args()
F = os.path.join(a.report, "figures"); os.makedirs(F, exist_ok=True)

NAME = {"cora": "Cora", "citeseer": "Citeseer", "pubmed": "PubMed", "cs": "Coauthor-CS", "physics": "Coauthor-Physics",
        "photo": "Amazon-Photo", "computers": "Amazon-Computers", "wikics": "WikiCS", "roman_empire": "Roman-empire",
        "amazon_ratings": "Amazon-ratings", "squirrel_filtered": "Squirrel-filtered", "actor": "Actor"}
INF = ["cora", "citeseer", "pubmed", "cs", "physics", "photo", "computers", "wikics", "roman_empire"]
ALL = INF + ["amazon_ratings", "squirrel_filtered", "actor"]
VIEW = ["own  $X$", "1-hop  $SX$", "2-hop  $S^2X$", "high-pass  $(I-S)X$"]
VCOL = ["#1F3A5F", "#8CC2BC", "#2A7F7A", "#C0504D"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42, "axes.edgecolor": "#51606F", "xtick.color": "#51606F", "ytick.color": "#1E2833"})

# ---- (a) view weights
W = collections.defaultdict(list)
for l in open(os.path.join(H, "results", "view_weights.jsonl")):
    r = json.loads(l); W[r["dataset"]].append(r["weights"])
mw = {d: np.mean(W[d], axis=0) for d in INF}
summary = {NAME[d]: [round(float(x), 2) for x in mw[d]] for d in INF}

fig, ax = plt.subplots(figsize=(3.35, 2.45))
order = INF[::-1]
for i, d in enumerate(order):
    left = 0.0
    for v in range(4):
        ax.barh(i, mw[d][v], left=left, color=VCOL[v], height=0.68, edgecolor="white", linewidth=0.8)
        if mw[d][v] >= 0.12:
            ax.text(left + mw[d][v] / 2, i, f"{mw[d][v]:.2f}", ha="center", va="center", fontsize=6.3,
                    color="white" if v in (0, 2, 3) else "#1E2833")
        left += mw[d][v]
ax.set_yticks(range(len(order))); ax.set_yticklabels([NAME[d] for d in order])
ax.set_xlim(0, 1); ax.set_xticks([0, 0.25, 0.5, 0.75, 1]); ax.set_xlabel("weight $w_h$ (mean of 6 runs)")
ax.tick_params(axis="y", length=0)
ax.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in VCOL], VIEW, ncol=2, fontsize=6.5, frameon=False,
          loc="lower center", bbox_to_anchor=(0.42, 1.0), handlelength=1.0, columnspacing=0.9)
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(F, "view_weights.pdf")); plt.close(fig)

# ---- (b) cost ratio LAMC / SmoothKM (time and memory)
C = collections.defaultdict(list)
for l in open(os.path.join(H, "results", "cost.jsonl")):
    r = json.loads(l)
    if "error" in r: continue
    C[(r["dataset"], r["method"])].append((r["seconds"], r["peak_extra_mb"]))
med = {k: np.median(np.array(v), axis=0) for k, v in C.items()}
ratios = {d: med[(d, "LAMC")] / med[(d, "K0-f32")] for d in ALL if (d, "LAMC") in med and (d, "K0-f32") in med}
fig, ax = plt.subplots(figsize=(3.35, 2.45))
order = sorted(ratios, key=lambda d: ratios[d][1])[::-1]
for i, d in enumerate(order):
    t, m = ratios[d]
    ax.plot([min(t, m), max(t, m)], [i, i], color="#D6DEE6", lw=1.6, zorder=1)
    ax.scatter([m], [i], marker="s", s=20, color="#2A7F7A" if m < 1 else "#C0504D", zorder=3)
    ax.scatter([t], [i], marker="o", s=18, facecolor="white", edgecolor="#1F3A5F", linewidth=1.1, zorder=3)
ax.axvline(1, color="#51606F", lw=0.9)
ax.set_xscale("log"); ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
ax.set_xticks([0.2, 0.5, 1, 2, 5]); ax.set_xticklabels(["0.2×", "0.5×", "1×", "2×", "5×"])
ax.set_xlim(0.15, 7)
ax.set_yticks(range(len(order))); ax.set_yticklabels([NAME[d] for d in order]); ax.tick_params(axis="y", length=0)
ax.set_xlabel("cost of LAMC / cost of SmoothKM")
ax.scatter([], [], marker="s", s=20, color="#2A7F7A", label="memory (lighter)")
ax.scatter([], [], marker="s", s=20, color="#C0504D", label="memory (heavier)")
ax.scatter([], [], marker="o", s=18, facecolor="white", edgecolor="#1F3A5F", label="time")
ax.legend(fontsize=6.5, frameon=False, loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=3, handletextpad=0.2, columnspacing=0.8)
ax.grid(axis="x", color="#E6E9ED", lw=0.6, which="both")
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(F, "cost_ratio.pdf")); plt.close(fig)

json.dump({"view_weights_mean": summary, "cost_ratio_time_mem": {NAME[d]: [round(float(x), 2) for x in ratios[d]] for d in ratios}},
          open(os.path.join(H, "results", "figures_extra.json"), "w"), indent=1)
print(json.dumps(summary)); print({NAME[d]: [round(float(x), 2) for x in ratios[d]] for d in ratios})
