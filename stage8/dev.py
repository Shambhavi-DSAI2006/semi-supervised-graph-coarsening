"""Development check on seed 99 (validation accuracy only; never reported as a result)."""
import os, sys, json, time, importlib.util
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__))
for p in ["../stage2", "../stage6", "../stage7"]: sys.path.insert(0, os.path.join(H, p))
sys.path.insert(0, H)
import common as C, coarsen as Cz, train as T, cgc_adapter as A
import method as M
spec = importlib.util.spec_from_file_location("s7run", os.path.join(H, "../stage7/run.py")); R7 = importlib.util.module_from_spec(spec); spec.loader.exec_module(R7)
spec = importlib.util.spec_from_file_location("s2b", os.path.join(H, "../stage2b/run.py")); S2b = importlib.util.module_from_spec(spec); spec.loader.exec_module(S2b)
C.ROOT = "dataset"; torch.set_num_threads(2)
def load(ds): return S2b.load(ds)
def build(m, data, few, size, seed):
    if m == "full": return data.x, data.edge_index, None, torch.where(few, data.y, torch.full_like(data.y, -1)), {}
    if m == "K0": x, ei, ew, y = R7.kmeans_graph("K0", data, few, size, seed); return x, ei, ew, y, {}
    if m == "loukas":
        part = Cz.run_method("loukas", data, few, size / data.num_nodes, seed); x, ei, ew, y, st = T.coarse_graph(part, data, few); return x, ei, ew, y, {"n": st["super_nodes"]}
    if m == "CGC": x, ei, ew, y, _ = A.condense(data, few, 1.0, None, seed); return x, ei, ew, y, {}
    abl = {"ours": {}, "-reweight": dict(reweight=False), "-eig": dict(use_eig=False), "-anchors": dict(anchors=False),
           "-sparsify": dict(sparsify=False), "-learnw": dict(learn_weights=False)}[m]
    return M.coarsen(data, few, size, seed, **abl)
out = open("results/dev.jsonl", "a")
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 99
METHODS = sys.argv[2].split(",") if len(sys.argv) > 2 else ["full", "K0", "loukas", "CGC", "ours", "-reweight", "-eig", "-anchors", "-sparsify", "-learnw"]
for ds in sys.argv[1].split(","):
    base = load(ds); data = C.random_split(base, SEED)
    for k in [1, 5]:
        few = C.sample_train(data, k, SEED); size = int(0.02 * data.num_nodes)
        for m in METHODS:
            for gnn in ["gcn", "sage"]:
                if m == "CGC" and gnn == "sage": continue
                t0 = time.perf_counter()
                try:
                    x, ei, ew, y, info = build(m, data, few, size, SEED); ct = time.perf_counter() - t0
                    best = C.fit(gnn, "S", x, ei, ew, y, data, SEED)
                    rec = dict(seed=SEED, ds=ds, k=k, m=m, gnn=gnn, val=round(best["val"], 3), n=int(x.shape[0]), secs=round(ct, 2), info=info)
                except Exception as e:
                    rec = dict(seed=SEED, ds=ds, k=k, m=m, gnn=gnn, err=str(e)[:200])
                out.write(json.dumps(rec) + "\n"); out.flush()
                print(rec, flush=True)
