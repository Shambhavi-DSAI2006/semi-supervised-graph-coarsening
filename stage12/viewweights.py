"""View weights that LAMC's leave-one-out test assigns on each dataset (for the report's view-weight figure).

Re-runs the exact LAMC configuration of run.py (same splits, same labelled nodes) and records
info["block_weights"], which run.py does not store. Writes results/view_weights.jsonl.
Usage: THREADS=1 python3 viewweights.py
"""
import json, os, sys
sys.argv = sys.argv[:1]
import run as RN

OUT = os.path.join(RN.H, "results", "view_weights.jsonl")
DS = ["cora", "citeseer", "pubmed", "cs", "physics", "photo", "computers", "wikics",
      "roman_empire", "amazon_ratings", "squirrel_filtered", "actor"]
with open(OUT, "w") as f:
    for ds in DS:
        base = RN.load(ds)
        for seed in (110, 111, 112):
            data = RN.C.random_split(base, seed)
            for k in (5, 20):
                few = RN.C.sample_train(data, k, seed)
                *_, info = RN.build("LAMC", data, few, RN.budget(0.02, data), seed, ds, k)
                rec = dict(dataset=ds, seed=seed, k=k, weights=info["block_weights"],
                           feature_homophily=info.get("feature_homophily"))
                f.write(json.dumps(rec) + "\n"); f.flush()
                print(rec, flush=True)
