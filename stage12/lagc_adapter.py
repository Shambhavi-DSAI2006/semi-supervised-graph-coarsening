"""LAGC (Kumar et al., UAI 2024; official code github.com/Archit2000/LAGC, file 'LAGC Test, Train, Validate.py')
adapted to the few-label setting.

What is kept exactly: the LAGC update rule (function `update` in the official script, lines 270-301), its initialisation
(scipy sparse random C and X_tilde, density 0.15, random_state=1), the number of iterations (20), the published
fine-tuned hyperparameters (Parameters_Fine_Tuned.csv), and the coarse graph LAGC builds (C binarised by argmax;
super-edges from C^T L C with off-diagonal weights >= 0.1, i.e. P^T A P).

What is changed, and why:
1. Labels. In the official script `train_mask = int(0.1 * N)` is an integer, so `P[train_mask, :] = 0` blanks the label of
   ONE node: the true labels of all other nodes (test nodes included) enter the coarsening objective, and accuracy is
   computed over all nodes. Here P contains only our training labels (1/5/20 per class); every other row is zero.
2. Evaluation. The partition is evaluated by the same pipeline as every other method (super-node features = member mean,
   super-node label = majority of training labels, same GNN trainer, early stopping on our validation nodes, test on our
   1,000 test nodes).
3. Ratio. Published parameters exist for ratios {0.05, 0.1, 0.3} (Cora, Citeseer) and {0.01, 0.03, 0.05} (others).
   We use the parameters of the nearest published ratio (ties -> the smaller ratio). This rule was fixed before any run.
4. Row normalisation of C and X_tilde is vectorised (identical arithmetic to the official per-row loop).
"""
import csv, os
import numpy as np, scipy.sparse as sp, torch
from scipy.stats import rv_continuous

LAGC_DIR = os.environ.get("LAGC_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ext", "LAGC"))
NAMES = {"cora": "Cora", "citeseer": "Citeseer", "pubmed": "Pubmed", "cs": "CS", "physics": "Physics"}


def params(ds, ratio):
    rows = [r for r in csv.DictReader(open(os.path.join(LAGC_DIR, "Parameters_Fine_Tuned.csv")))
            if r["Dataset"] == NAMES.get(ds) and r["Experiment"] == "LAGC"]
    if not rows: raise KeyError(f"no published LAGC parameters for {ds}")
    rows.sort(key=lambda r: (abs(float(r["Ratio"]) - ratio), float(r["Ratio"])))
    r = rows[0]
    return float(r["Ratio"]), [float(r[k]) for k in ("Alpha", "Beta", "Gamma", "Lambda", "Delta")]


class _Dist(rv_continuous):
    def _rvs(self, size=None, random_state=None):
        return random_state.standard_normal(size)


def coarsen(data, few, size, seed, ds, iters=20, thresh=1e-10, leak=False):
    """leak=True reproduces the released script's label use (all labels): a sanity check only, never a reported method."""
    if leak: few = torch.ones_like(few)
    n, F = data.x.shape
    k = size
    pub_ratio, (alpha, beta, gamma, lam, delta) = params(ds, size / n)
    ei = data.edge_index.numpy()
    A = torch.zeros((n, n)); A[ei[0], ei[1]] = 1.0                       # dense adjacency, as in the official script
    theta = torch.diag(A.sum(1)) - A                                     # Laplacian
    X = data.x.float()
    ncls = int(data.y.max()) + 1
    Pm = torch.zeros((n, ncls)); idx = torch.where(few)[0]; Pm[idx, data.y[idx]] = 1.0   # ONLY training labels
    dist = _Dist(seed=1)();
    X_tilde = torch.tensor(sp.random(k, F, density=0.15, random_state=1, data_rvs=dist.rvs).toarray(), dtype=torch.float32)
    C = torch.tensor(sp.random(n, k, density=0.15, random_state=1, data_rvs=dist.rvs).toarray(), dtype=torch.float32)
    ones = torch.ones((k, k)); J = torch.ones((k, k)) / k; zeros = torch.zeros((n, k))
    L = 1 / k
    for _ in range(iters):                                               # official `update`, unchanged arithmetic
        thetaC = theta @ C; CT = C.T; XtT = X_tilde.T; CXt = C @ X_tilde
        br = torch.linalg.pinv(CT @ thetaC + J)
        t1 = -2 * gamma * (thetaC @ br)
        t2 = alpha * (CXt - X) @ XtT
        t3 = 2 * (thetaC @ X_tilde) @ XtT
        t4 = lam * (C @ ones)
        t5 = 2 * beta * (thetaC @ (CT @ thetaC))
        t6 = delta * Pm @ (CT @ Pm).T
        Cn = (C - (t1 + t2 + t3 + t4 + t5 + t6) / L).maximum(zeros)
        Xn = torch.linalg.pinv(CT @ thetaC * (2 / alpha) + CT @ C) @ CT @ X
        Cn[Cn < thresh] = thresh
        Cn = Cn / Cn.abs().sum(1, keepdim=True)
        Xn = Xn / Xn.abs().sum(1, keepdim=True).clamp_min(1e-30)
        X_tilde, C = Xn, Cn
    g = C.argmax(1).numpy()
    _, g = np.unique(g, return_inverse=True)
    K = int(g.max()) + 1
    P = sp.csr_matrix((np.ones(n), (np.arange(n), g)), shape=(n, K))
    As = sp.csr_matrix((np.ones(ei.shape[1]), (ei[0], ei[1])), shape=(n, n))
    W = (P.T @ As @ P).tocoo(); keep = (W.row != W.col) & (W.data >= 0.1)
    cnt = np.asarray(P.sum(0)).ravel()
    xs = torch.tensor(np.asarray(P.T @ data.x.numpy()) / cnt[:, None], dtype=torch.float32)
    yk = np.where(few.numpy(), data.y.numpy(), -1); L_ = np.where(yk >= 0)[0]
    yc = torch.full((K,), -1, dtype=torch.long)
    if len(L_):
        pairs = np.stack([g[L_], yk[L_]], 1); uniq, c_ = np.unique(pairs, axis=0, return_counts=True); best = {}
        for (k_, cls), m in zip(uniq, c_):
            if m > best.get(k_, (0, -1))[0]: best[k_] = (m, cls)
        for k_, (_, cls) in best.items(): yc[k_] = int(cls)
    ein = torch.tensor(np.stack([W.row[keep], W.col[keep]]), dtype=torch.long)
    ew = torch.tensor(W.data[keep], dtype=torch.float32)
    return xs, ein, ew, yc, dict(super_nodes=K, requested=k, lagc_ratio_params=pub_ratio, labels_kept=int((yc >= 0).sum()))
