"""Run Stage 7 (PROTOCOL.md). From the stage7/ folder:

    python run.py                          # tuning (seed 20) then main runs (seeds 40-49), resumable
    python run.py --datasets cora --seeds 40
    python run.py --smoke                  # seed 99, one budget, test accuracy never stored
"""
import argparse, importlib.util, json, os, sys, time, traceback

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "stage2"))
sys.path.insert(0, os.path.join(HERE, "..", "stage6"))
sys.path.insert(0, HERE)
import coarsen as Cz        # noqa: E402  (Stage 2)
import train as T           # noqa: E402  (Stage 2: coarse_graph)
import guided as G          # noqa: E402  (Stage 6: K0 / K2)
import common as C          # noqa: E402
import cgc_adapter as A     # noqa: E402

BUDGETS = [1, 5, 20]
F_RATIO = 0.02
GRID = [dict(alpha=a, adj_T=t, tau=1, aug_ratio=0.5) for a in (1, 7) for t in (0.8, 0.9, 0.95)]


# The label-free embedding PCA64(S^2 X) depends only on the graph and the seed, so it is computed
# once per (dataset, seed) and reused by K0/K2 at every size and budget. Its measured cost (time,
# memory) is added to every run that reuses it, so reported costs are those of running from scratch.
_EMB = {}
_embed_orig = G.embed
EXTRA = {"secs": 0.0, "mb": 0.0}


def _embed_cached(A_, x, seed):
    key = (A_.shape[0], A_.nnz, float(x[:50].sum()), seed)
    if key not in _EMB:
        with C.PeakRSS() as m:
            t0 = time.perf_counter()
            Z = _embed_orig(A_, x, seed)
            secs = time.perf_counter() - t0
        _EMB.clear()                                  # keep one dataset/seed in memory
        _EMB[key] = (Z, secs, m.mb)
        return Z                                      # measured directly in this run
    Z, secs, mb = _EMB[key]
    EXTRA["secs"] += secs; EXTRA["mb"] = max(EXTRA["mb"], mb)
    return Z


G.embed = _embed_cached


def kmeans_graph(variant, data, few, size, seed):
    n = data.num_nodes
    yk = np.where(few.numpy(), data.y.numpy(), -1)
    A_ = Cz.adjacency(data.edge_index, n)
    groups, info = G.partition(variant, A_, data.x.numpy(), yk, int(data.y.max()) + 1, (size + 0.5) / n, seed)
    part = Cz.Partition(groups, "count", info=info)
    x, ei, ew, y, _ = T.coarse_graph(part, data, few)
    return x, ei, ew, y


def build(method, data, few, seed, hp=None):
    """Returns (x, ei, ew, y) for the small graph."""
    M = int(few.sum())
    if method == "full":
        return data.x, data.edge_index, None, torch.where(few, data.y, torch.full_like(data.y, -1))
    if method in ("K2@M", "K0@M"):
        return kmeans_graph(method[:2], data, few, M, seed)
    if method in ("K2@F", "K0@F"):
        return kmeans_graph(method[:2], data, few, int(F_RATIO * data.num_nodes), seed)
    if method in ("loukas@F", "sgbgc_keep@F"):
        part = Cz.run_method(method.split("@")[0], data, few, F_RATIO, seed)
        x, ei, ew, y, _ = T.coarse_graph(part, data, few)
        return x, ei, ew, y
    if method.startswith("CGC"):
        x, ei, ew, y, _ = A.condense(data, few, 1.0, hp, seed)
        return x, ei, ew, y
    raise ValueError(method)


def one(method, data, few, seed, gnn="gcn", trainer="S", hp=None, keep_test=True):
    EXTRA.update(secs=0.0, mb=0.0)
    with C.PeakRSS() as mc:
        t0 = time.perf_counter()
        x, ei, ew, y = build(method, data, few, seed, hp)
        secs = time.perf_counter() - t0 + EXTRA["secs"]
    mc.mb = max(mc.mb, EXTRA["mb"])
    n_cls = int(data.y.max()) + 1
    with C.PeakRSS() as mt:
        spe = C.train_seconds_per_epoch(gnn, x, ei, ew, y, n_cls, seed, epochs=20)
    best = C.fit(gnn, trainer, x, ei, ew, y, data, seed)
    rec = dict(method=method, gnn=gnn, trainer=trainer, hp=hp, nodes=int(x.shape[0]), edges=int(ei.shape[1]),
               labelled_nodes=int((y >= 0).sum()), coarsen_seconds=round(secs, 4), coarsen_mb=round(mc.mb, 1),
               train_sec_per_epoch=round(spe, 5), train_mb=round(mt.mb, 1), val=best["val"], best_epoch=best["epoch"])
    if keep_test:
        rec["test"] = best["test"]
    return rec


def done_keys(path):
    keys = set()
    if os.path.exists(path):
        for line in open(path):
            r = json.loads(line)
            keys.add((r["phase"], r["dataset"], r["seed"], r["k"], r["method"], r["gnn"], r["trainer"],
                      json.dumps(r.get("hp"), sort_keys=True)))
    return keys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", default=C.DATASETS)
    ap.add_argument("--seeds", nargs="+", type=int, default=list(range(40, 50)))
    ap.add_argument("--budgets", nargs="+", type=int, default=BUDGETS)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    torch.set_num_threads(int(os.environ.get("THREADS", "2")))
    os.makedirs("results", exist_ok=True)
    out = a.out or os.path.join("results", "smoke.jsonl" if a.smoke else "results.jsonl")
    if a.smoke:
        a.seeds, a.budgets = [99], [5]
    done = done_keys(out)

    def emit(phase, ds, seed, k, rec):
        rec = dict(phase=phase, dataset=ds, seed=seed, k=k, **rec)
        with open(out, "a") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"[{phase}] {ds} s{seed} k{k} {rec['method']:13s} {rec['gnn']} {rec['trainer']} "
              f"n={rec['nodes']} val={rec['val']:.3f} t={rec['coarsen_seconds']:.2f}s", flush=True)

    def run(phase, ds, seed, k, data, few, method, gnn="gcn", trainer="S", hp=None):
        key = (phase, ds, seed, k, method, gnn, trainer, json.dumps(hp, sort_keys=True))
        if key in done:
            return
        try:
            rec = one(method, data, few, seed, gnn, trainer, hp, keep_test=not a.smoke and phase == "main")
        except Exception as e:                       # recorded, never silently dropped
            traceback.print_exc()
            rec = dict(method=method, gnn=gnn, trainer=trainer, hp=hp, nodes=0, edges=0, val=-1.0,
                       coarsen_seconds=0.0, error=f"{type(e).__name__}: {e}"[:300])
        emit(phase, ds, seed, k, rec)
        done.add(key)

    for ds in a.datasets:
        base = C.load(ds)
        # ---- tuning on seed 20 (CGC-tuned: 6 configurations x 2 trainers)
        tuned = {}
        tseed = 99 if a.smoke else 20
        data = C.random_split(base, tseed)
        for k in a.budgets:
            few = C.sample_train(data, k, tseed)
            for hp in GRID:
                for tr in ("S", "C"):
                    run("tune", ds, tseed, k, data, few, "CGC", "gcn", tr, hp)
        recs = [json.loads(l) for l in open(out)] if os.path.exists(out) else []
        for k in a.budgets:
            cand = [r for r in recs if r["phase"] == "tune" and r["dataset"] == ds and r["k"] == k
                    and r["seed"] == tseed and "error" not in r]
            b = max(cand, key=lambda r: r["val"])     # first best wins ties (grid order)
            tuned[k] = (b["hp"], b["trainer"])
            print(f"tuned {ds} k={k}: {b['hp']} trainer {b['trainer']} val {b['val']:.3f}", flush=True)
        # ---- main runs
        for seed in a.seeds:
            data = C.random_split(base, seed)
            for k in a.budgets:
                few = C.sample_train(data, k, seed)
                hp, tr = tuned[k]
                jobs = [("full", "gcn", "S", None), ("full", "sage", "S", None),
                        ("K2@M", "gcn", "S", None), ("K0@M", "gcn", "S", None), ("K2@M", "sage", "S", None),
                        ("CGC-default", "gcn", "C", A.DEFAULT), ("CGC-tuned", "gcn", tr, hp),
                        ("CGC-tuned", "sage", "S", hp),
                        ("K2@F", "gcn", "S", None), ("K0@F", "gcn", "S", None),
                        ("loukas@F", "gcn", "S", None), ("sgbgc_keep@F", "gcn", "S", None)]
                for m, g, t, h in jobs:
                    run("main", ds, seed, k, data, few, m, g, t, h)


if __name__ == "__main__":
    main()
