"""Figure for the Stage 7 README: accuracy at 1 and 5 labels per class. From stage7/: python figures_plot.py"""
import json
from collections import defaultdict
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import DATASETS, NAME

acc = defaultdict(list)
for l in open("results/results.jsonl"):
    r = json.loads(l)
    if r["phase"] == "main" and r["gnn"] == "gcn" and "error" not in r:
        acc[(r["dataset"], r["k"], r["method"])].append(100 * r["test"])
S = [("CGC-tuned", "CGC (tuned), size = #labels", "#2a78d6", "o"),
     ("K2@M", "K2, size = #labels", "#eb6834", "s"),
     ("K2@F", "K2, size = 2% of nodes", "#1baf7a", "D")]
INK, MUTED, GRID = "#1f1f1e", "#6b6a65", "#e4e3de"
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
ys = np.arange(len(DATASETS))[::-1]
for ax, k in zip(axes, [1, 5]):
    for y, ds in zip(ys, DATASETS):
        f = np.mean(acc[(ds, k, "full")])
        ax.plot([f, f], [y - 0.3, y + 0.3], color=MUTED, lw=2, solid_capstyle="round",
                label="Full graph" if y == ys[0] else None)
        for i, (m, lab, c, mk) in enumerate(S):
            ax.scatter(np.mean(acc[(ds, k, m)]), y + (i - 1) * 0.18, s=46, color=c, marker=mk,
                       edgecolor="#fcfcfb", linewidth=1.5, zorder=3, label=lab if y == ys[0] else None)
    ax.set_title(f"{k} label{'s' if k > 1 else ''} per class", color=INK, fontsize=11, loc="left")
    ax.set_xlabel("Test accuracy (%), mean of 10 seeds", color=MUTED, fontsize=9)
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=MUTED, labelsize=9, length=0)
axes[0].set_yticks(ys, [NAME[d] for d in DATASETS], color=INK)
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=4, frameon=False, fontsize=9, labelcolor=INK)
fig.tight_layout(rect=(0, 0.08, 1, 1))
fig.savefig("figures/gap.png", dpi=150, facecolor="#fcfcfb")
