"""Stage 8 runner (PROTOCOL.md). From stage8/:
   python run.py main --datasets cora ...      python run.py noise      python run.py ablation      (resumable)"""
import argparse, json, os, sys, time, traceback, importlib.util
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__))
for p in ["../stage2", "../stage6", "../stage7"]: sys.path.insert(0, os.path.join(H, p))
sys.path.insert(0, H)
import common as C, coarsen as Cz, train as T, cgc_adapter as A
import method as M
def _mod(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(H, path)); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
R7 = _mod("s7run", "../stage7/run.py"); S2b = _mod("s2b", "../stage2b/run.py")
C.ROOT = "dataset"
DATASETS = ["cora", "citeseer", "pubmed", "cs", "photo", "computers", "wikics", "roman_empire", "amazon_ratings"]
CGC_HP = json.load(open(os.path.join(H, "cgc_tuned.json")))
ABL = {"LAC": {}, "LAC-noreweight": dict(reweight=False), "LAC-noanchors": dict(anchors=False), "LAC-nosparsify": dict(sparsify=False),
       "LAC-equalw": dict(learn_weights=False), "LAC+eig": dict(use_eig=True)}


def build(m, data, few, size, seed, ds, k):
    if m == "full":
        return data.x, data.edge_index, None, torch.where(few, data.y, torch.full_like(data.y, -1)), {}
    if m in ("K0", "K2"):
        x, ei, ew, y = R7.kmeans_graph(m, data, few, size, seed); return x, ei, ew, y, {}
    if m in ("loukas", "sgbgc"):
        part = Cz.run_method(m, data, few, size / data.num_nodes, seed); x, ei, ew, y, st = T.coarse_graph(part, data, few); return x, ei, ew, y, {}
    if m == "CGC":
        hp, tr = CGC_HP[f"{ds}|{k}"]; x, ei, ew, y, _ = A.condense(data, few, 1.0, hp, seed); return x, ei, ew, y, {"trainer": tr}
    return M.coarsen(data, few, size, seed, **ABL[m])


def noisy(data, few, kind, seed):
    rng = np.random.default_rng(1000 + seed)
    d = type(data)(x=data.x, y=data.y.clone(), edge_index=data.edge_index, val_mask=data.val_mask, test_mask=data.test_mask)
    if kind == "label":
        idx = torch.where(few)[0].numpy(); flip = rng.choice(idx, int(round(0.2 * len(idx))), replace=False)
        ncls = int(data.y.max()) + 1
        for i in flip:
            d.y[i] = int((int(data.y[i]) + rng.integers(1, ncls)) % ncls)
    elif kind == "edge":
        m = int(0.2 * data.edge_index.shape[1] / 2)
        a, b = rng.integers(0, data.num_nodes, m), rng.integers(0, data.num_nodes, m)
        keep = a != b; a, b = a[keep], b[keep]
        add = torch.tensor(np.stack([np.concatenate([a, b]), np.concatenate([b, a])]), dtype=torch.long)
        d.edge_index = torch.cat([data.edge_index, add], 1)
    return d


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("mode"); ap.add_argument("--datasets", nargs="+"); ap.add_argument("--seeds", nargs="+", type=int, default=list(range(60, 70)))
    a = ap.parse_args(); torch.set_num_threads(int(os.environ.get("THREADS", "2")))
    out = os.path.join("results", f"{a.mode}.jsonl"); os.makedirs("results", exist_ok=True)
    done = set()
    if os.path.exists(out):
        for l in open(out):
            r = json.loads(l); done.add((r["dataset"], r["seed"], r["k"], r["method"], r["gnn"], r.get("noise")))
    if a.mode == "main":
        dss, ks, noises = a.datasets or DATASETS, [1, 5, 20], [None]
        jobs = [("full", "gcn"), ("full", "sage"), ("K0", "gcn"), ("K0", "sage"), ("LAC", "gcn"), ("LAC", "sage"), ("K2", "gcn"), ("loukas", "gcn"), ("sgbgc", "gcn"), ("CGC", "gcn")]
    elif a.mode == "noise":
        dss, ks, noises = a.datasets or ["cora", "photo", "wikics", "roman_empire"], [20], ["label", "edge"]
        jobs = [(m, g) for m in ("full", "K0", "LAC") for g in ("gcn", "sage")]
    else:
        dss, ks, noises = a.datasets or ["cora", "photo", "roman_empire"], [5], [None]
        jobs = [(m, g) for m in ABL if m != "LAC" for g in ("gcn", "sage")]
    for ds in dss:
        base = S2b.load(ds)
        for seed in a.seeds:
            data = C.random_split(base, seed)
            for k in ks:
                few = C.sample_train(data, k, seed); size = int(0.02 * data.num_nodes)
                for nz in noises:
                    d = noisy(data, few, nz, seed) if nz else data
                    for m, gnn in jobs:
                        if m == "CGC" and f"{ds}|{k}" not in CGC_HP:
                            continue
                        key = (ds, seed, k, m, gnn, nz)
                        if key in done:
                            continue
                        rec = dict(dataset=ds, seed=seed, k=k, method=m, gnn=gnn, noise=nz)
                        try:
                            with C.PeakRSS() as pm:
                                t0 = time.perf_counter(); x, ei, ew, y, info = build(m, d, few, size, seed, ds, k); secs = time.perf_counter() - t0
                            tr = info.pop("trainer", "S") if gnn == "gcn" else "S"
                            best = C.fit(gnn, tr, x, ei, ew, y, d, seed)
                            rec.update(test=best["test"], val=best["val"], nodes=int(x.shape[0]), edges=int(ei.shape[1]), labelled=int((y >= 0).sum()),
                                       coarsen_seconds=round(secs, 3), coarsen_mb=round(pm.mb, 1), info={k_: v for k_, v in info.items() if k_ != "block_weights"} | ({"w": info["block_weights"]} if "block_weights" in info else {}))
                        except Exception as e:
                            traceback.print_exc(); rec["error"] = f"{type(e).__name__}: {e}"[:300]
                        with open(out, "a") as f:
                            f.write(json.dumps(rec) + "\n")
                        done.add(key)
                        print(ds, seed, k, nz, m, gnn, rec.get("test", rec.get("error")), rec.get("coarsen_seconds"), flush=True)


if __name__ == "__main__":
    main()
