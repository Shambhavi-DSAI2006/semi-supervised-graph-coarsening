"""Stage 2b: SGBGC vs SGBGC-keep on datasets not used in the SGBGC paper (PROTOCOL.md).
From stage2b/:  python run.py [--datasets ...] [--seeds ...] [--smoke]"""
import argparse, json, os, sys, time, traceback

import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "stage2"))
sys.path.insert(0, os.path.join(HERE, "..", "stage7"))
import coarsen as Cz      # noqa: E402  Stage 2 methods (sgbgc, sgbgc_keep)
import train as T         # noqa: E402  Stage 2 coarse_graph
import data as D          # noqa: E402  Stage 2 sample_train (budgets)
import common as C        # noqa: E402  Stage 7 loaders, random_split, sparse GCN trainer

DATASETS = ["photo", "computers", "wikics", "roman_empire", "amazon_ratings"]
BUDGETS = ["5pc", "20pc", "10pct", "pool"]
RATIOS = [0.3, 0.1]


def load(name):
    if name == "wikics":
        from torch_geometric.datasets import WikiCS
        d = WikiCS(os.path.join("dataset", "wikics"), is_undirected=True)[0]
        return type(d)(x=d.x.float(), y=d.y.long(), edge_index=d.edge_index)
    return C.load(name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", default=DATASETS)
    ap.add_argument("--seeds", nargs="+", type=int, default=list(range(50, 60)))
    ap.add_argument("--budgets", nargs="+", default=BUDGETS)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    torch.set_num_threads(int(os.environ.get("THREADS", "2")))
    out = os.path.join("results", "smoke.jsonl" if a.smoke else "results.jsonl")
    if a.smoke:
        a.seeds = [99]
    done = set()
    if os.path.exists(out):
        for l in open(out):
            r = json.loads(l); done.add((r["dataset"], r["seed"], r["budget"], r["method"], r["ratio"]))
    C.ROOT = "dataset"
    for ds in a.datasets:
        base = load(ds)
        for seed in a.seeds:
            data = C.random_split(base, seed)
            for budget in a.budgets:
                few = D.sample_train(data, budget, seed)
                jobs = [("full", None)] + [(m, r) for r in RATIOS for m in ("sgbgc", "sgbgc_keep")]
                for m, r in jobs:
                    key = (ds, seed, budget, m, r)
                    if key in done:
                        continue
                    rec = dict(dataset=ds, seed=seed, budget=budget, method=m, ratio=r, n_train=int(few.sum()))
                    try:
                        t0 = time.perf_counter()
                        if m == "full":
                            x, ei, ew = data.x, data.edge_index, None
                            y = torch.where(few, data.y, torch.full_like(data.y, -1))
                            rec.update(super_nodes=data.num_nodes, nodes_kept=data.num_nodes)
                        else:
                            part = Cz.run_method(m, data, few, r, seed)
                            x, ei, ew, y, st = T.coarse_graph(part, data, few)
                            rec.update(super_nodes=int(st["super_nodes"]), nodes_kept=int(st["nodes_kept"]))
                        rec["coarsen_seconds"] = round(time.perf_counter() - t0, 3)
                        best = C.fit("gcn", "S", x, ei, ew, y, data, seed)
                        rec.update(val=best["val"])
                        if not a.smoke:
                            rec["test"] = best["test"]
                    except Exception as e:
                        traceback.print_exc()
                        rec["error"] = f"{type(e).__name__}: {e}"[:300]
                    with open(out, "a") as f:
                        f.write(json.dumps(rec) + "\n")
                    done.add(key)
                    print(f"{ds} s{seed} {budget:5s} {m:10s} r={r} kept={rec.get('nodes_kept')} "
                          f"val={rec.get('val', -1):.3f} t={rec.get('coarsen_seconds', 0)}s", flush=True)


if __name__ == "__main__":
    main()
