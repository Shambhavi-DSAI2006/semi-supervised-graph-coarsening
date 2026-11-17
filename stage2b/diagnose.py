"""Exploratory diagnostic (not part of the decision): how class-mixed are SGBGC-keep's balls?
Purity = share of a ball's members (all nodes, true labels) in its most common class, weighted by size."""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "stage2")); sys.path.insert(0, os.path.join(HERE, "..", "stage7")); sys.path.insert(0, HERE)
import coarsen as Cz, data as D, common as C
from run import load
C.ROOT = "dataset"
rows = []
for ds in ["cora", "citeseer", "photo", "computers", "wikics", "roman_empire", "amazon_ratings"]:
    base = load(ds) if ds not in ("cora", "citeseer") else C.load(ds)
    data = C.random_split(base, 50); few = D.sample_train(data, "20pc", 50)
    ei = data.edge_index; n = data.num_nodes
    deg = ei.shape[1] / n
    homo = float((data.y[ei[0]] == data.y[ei[1]]).float().mean())
    out = dict(dataset=ds, avg_degree=round(deg, 1), edge_homophily=round(homo, 2))
    for r in (0.3, 0.1):
        part = Cz.run_method("sgbgc_keep", data, few, r, 50)
        y = data.y.numpy(); tot = 0; good = 0
        for g in part.groups:
            g = np.asarray(g)
            if len(g) == 0: continue
            tot += len(g); good += np.bincount(y[g]).max()
        out[f"purity_{int(r*100)}"] = round(good / tot, 3)
    rows.append(out); print(out, flush=True)
json.dump([{k:(float(v) if hasattr(v,"item") else v) for k,v in r.items()} for r in rows], open("results/diagnostic.json", "w"), indent=1)
