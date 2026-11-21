"""Development check (seeds 96/97, validation only)."""
import os, sys, json, time, importlib.util
import torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
spec = importlib.util.spec_from_file_location("s8", os.path.join(H, "../stage8/run.py")); S8 = importlib.util.module_from_spec(spec); spec.loader.exec_module(S8)
import cpc as M, soft
C = S8.C; C.ROOT = "dataset"; torch.set_num_threads(2)
VAR = {"CPC": {}, "CPC-nocompat": dict(use_compat=False), "CPC-noprofile": dict(use_profile=False), "CPC-b1": dict(beta=1.0), "CPC-hard": dict(label_mode="hard"), "CPC-mixed": dict(label_mode="mixed")}
dss, methods, seeds = sys.argv[1].split(","), sys.argv[2].split(","), [int(s) for s in sys.argv[3].split(",")]
out = open("results/dev.jsonl", "a")
for ds in dss:
    base = S8.S2b.load(ds)
    for seed in seeds:
        data = C.random_split(base, seed)
        for k in [1, 5]:
            few = C.sample_train(data, k, seed); size = int(0.02 * data.num_nodes)
            for m in methods:
                for gnn in ["gcn", "sage"]:
                    t0 = time.perf_counter()
                    if m in VAR:
                        x, ei, ew, Ys, conf, info = M.coarsen(data, few, size, seed, **VAR[m]); ct = time.perf_counter() - t0
                        best = soft.fit_soft(gnn, x, ei, ew, Ys, conf, data, seed)
                    else:
                        x, ei, ew, y, info = S8.build(m, data, few, size, seed, ds, k); ct = time.perf_counter() - t0
                        best = C.fit(gnn, "S", x, ei, ew, y, data, seed)
                    rec = dict(ds=ds, seed=seed, k=k, m=m, gnn=gnn, val=round(best["val"], 3), secs=round(ct, 2),
                               info={kk: v for kk, v in info.items() if kk in ("belief_acc_unlabelled", "compat_diag", "mean_conf")})
                    out.write(json.dumps(rec) + "\n"); out.flush(); print(json.dumps(rec), flush=True)
