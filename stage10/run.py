"""Stage 10 runner (PROTOCOL.md). From stage10/:
   python run.py main --datasets cora citeseer      (resumable; results/main.jsonl)
   python run.py cost                               (one fresh process per measurement; results/cost.jsonl)
LAC is imported unchanged from stage8/method.py (frozen at 338dbd5).
[Restored on 2026-12-21 from the session record after the workspace holding the original was lost.]"""
import argparse, json, os, subprocess, sys, time, traceback, importlib.util
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__))
S8 = os.path.join(H, "..", "stage8")
for p in ["../stage2", "../stage6", "../stage7"]: sys.path.insert(0, os.path.join(H, p))
sys.path.insert(0, S8)


def _mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


R8 = _mod("s8run", os.path.join(S8, "run.py"))           # Stage 8 build(): full, K0, K2, loukas, sgbgc, LAC, LAC+eig
C, M, R7, G, S2b = R8.C, R8.M, R8.R7, R8.R7.G, R8.S2b
C.ROOT = os.path.join(S8, "dataset")
DATASETS = ["cora", "citeseer", "pubmed", "cs", "physics"]
SIZES = [0.02, 0.01, 0.005]
KS = [1, 3, 5]
SEEDS = list(range(70, 80))

# ---- K0 embedding: float64 as in Stage 6 ("orig") or float32 ("f32"); cached per (dataset, seed, variant) ----
_orig = R7._embed_orig
VARIANT = ["orig"]
_EMB = {}


def _embed32(A, x, seed):
    from sklearn.decomposition import PCA
    S = G.norm_adj(A).astype(np.float32).tocsr()
    X = np.asarray(x, dtype=np.float32); X = S @ X; X = S @ X
    return PCA(n_components=min(G.DIMS, X.shape[1], A.shape[0] - 1), random_state=seed).fit_transform(X)


def _embed(A, x, seed):
    key = (VARIANT[0], A.shape[0], A.nnz, float(x[:50].sum()), seed)
    if key not in _EMB:
        if len(_EMB) >= 2 or any(k[1:] != key[1:] for k in _EMB): _EMB.clear()
        _EMB[key] = (_orig if VARIANT[0] == "orig" else _embed32)(A, x, seed)
    return _EMB[key]


G.embed = _embed


def build(m, data, few, size, seed, ds, k):
    """Stage 8 build(); on Physics K0/K2 use the float32 embedding (float64 does not fit in memory)."""
    if m in ("K0", "K2", "K0-f32"):
        VARIANT[0] = "f32" if (m == "K0-f32" or ds == "physics") else "orig"
        return R8.build("K0" if m == "K0-f32" else m, data, few, size, seed, ds, k)
    return R8.build(m, data, few, size, seed, ds, k)
