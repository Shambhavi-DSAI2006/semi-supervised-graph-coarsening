"""Stage 12 development runs (seeds 90-92 only; never used for evaluation). From stage12/:
   python dev.py --methods K0-f32 M11 S1 S2 --datasets cora ...   -> dev/dev.jsonl (resumable)"""
import argparse, json, os, sys, time, importlib.util
import torch
H = os.path.dirname(os.path.abspath(__file__))


def _mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


R10 = _mod("s10run", os.path.join(H, "..", "stage10", "run.py"))
C, R8, S2b = R10.C, R10.R8, R10.S2b
M12 = _mod("s12method", os.path.join(H, "method.py"))
BASE = dict(anchor_cap="full", reweight=False, hp_block=True, rsvd_iter=4)
VARIANTS = {
    "M11": dict(BASE, embed="op_svd"),                          # Stage 11 method (frozen there)
    "S1": dict(BASE, embed="shared_svd"),                       # shared randomized basis
    "S2": dict(BASE, embed="shared_svd", reduce_dim=64),        # + embedding reduced to 64 dims before k-means
    "F1": dict(BASE, embed="op_svd", fast_orth=True),
    "F2": dict(BASE, embed="op_svd", fast_orth=True, reduce_dim=64),
    "S1d32": dict(BASE, embed="shared_svd", dim=32),
    "S1d128": dict(BASE, embed="shared_svd", dim=128),
}


def build(m, data, few, size, seed, ds, k):
    if m in VARIANTS:
        return M12.coarsen(data, few, size, seed, **VARIANTS[m])
    return R10.build(m, data, few, size, seed, ds, k)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", default=["cora", "citeseer", "cs", "photo", "roman_empire"])
    ap.add_argument("--methods", nargs="+", default=["K0-f32", "M11", "S1", "S2"])
    ap.add_argument("--sizes", nargs="+", type=float, default=[0.02, 0.005])
    ap.add_argument("--ks", nargs="+", type=int, default=[1, 5])
    ap.add_argument("--seeds", nargs="+", type=int, default=[90, 91, 92])
    a = ap.parse_args(); torch.set_num_threads(int(os.environ.get("THREADS", "1")))
    out = os.path.join(H, "dev", "dev.jsonl"); os.makedirs(os.path.dirname(out), exist_ok=True)
    done = set()
    if os.path.exists(out):
        for l in open(out):
            r = json.loads(l); done.add((r["dataset"], r["seed"], r["k"], r["size"], r["method"]))
    for ds in a.datasets:
        base = S2b.load(ds)
        for seed in a.seeds:
            assert seed >= 90 and seed < 100, "development seeds only"
            data = C.random_split(base, seed)
            for k in a.ks:
                few = C.sample_train(data, k, seed)
                for size in a.sizes:
                    for m in a.methods:
                        if (ds, seed, k, size, m) in done: continue
                        t0 = time.perf_counter()
                        x, ei, ew, y, info = build(m, data, few, max(int(size * data.num_nodes), 1), seed, ds, k)
                        secs = time.perf_counter() - t0
                        best = C.fit("gcn", "S", x, ei, ew, y, data, seed)
                        rec = dict(dataset=ds, seed=seed, k=k, size=size, method=m, test=best["test"], secs=round(secs, 3), labelled=int((y >= 0).sum()))
                        with open(out, "a") as f: f.write(json.dumps(rec) + "\n")
                        print(ds, seed, k, size, m, round(best["test"], 3), round(secs, 2), flush=True)
