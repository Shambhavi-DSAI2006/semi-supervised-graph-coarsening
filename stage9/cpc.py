"""Stage 9: CPC - Compatibility-Preserving Coarsening (training-free, few labels).

Principle: merge nodes that look alike AND sit in the same class pattern of neighbourhoods
("nouns surrounded by verbs" go together). The class-to-class connection pattern H
(compatibility matrix) is estimated from the few labels and refined over the graph, so the
same rule works on homophilous graphs (H diagonal) and heterophilous ones (H off-diagonal).

  1. Features: randomized truncated SVD of X (64-d), plus own / 1-hop / 2-hop blocks weighted
     by leave-one-out accuracy on the labelled nodes (Stage 8).
  2. Initial class beliefs P0: cosine nearest-class-mean on that embedding (works with 1 label/class).
     Labelled nodes: 0.7 * one-hot + 0.3 * P0 (a wrong label can be partly corrected).
  3. Compatibility refinement (3 rounds): H = row-normalised P^T A P; each node's belief is
     updated by how likely its neighbours' class profile is under each class:
        log P = log P0 + beta * (A P / deg) @ log(H)^T
  4. Signature = [embedding, beliefs P, neighbour class profile Q = A P / deg]; k-means.
  5. Every super-node gets a soft label = mean belief of its members (labelled members weight 3),
     and a confidence; the GNN trains on all super-nodes with soft labels, weighted by confidence.
  6. Super-edges = crossing-edge counts, top-10 per super-node.
"""
import numpy as np
import scipy.sparse as sp
import torch

D = dict(dim=64, tau=0.1, lam=0.7, beta=0.5, cap=10, rounds=3, w_lab=3.0, top_edges=10, kmeans_iter=20,
         use_compat=True, use_profile=True, label_mode="soft", mix=0.3)


def _unit(M):
    return M / np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-12)


def _softmax(S):
    S = S - S.max(1, keepdims=True)
    E = np.exp(S)
    return E / E.sum(1, keepdims=True)


def _kmeans(Z, k, seed, niter):
    import faiss
    Z = np.ascontiguousarray(Z, dtype=np.float32)
    if k >= len(Z):
        return np.arange(len(Z))
    km = faiss.Kmeans(Z.shape[1], k, niter=niter, seed=seed, verbose=False, min_points_per_centroid=1, max_points_per_centroid=10 ** 9)
    km.train(Z)
    return km.index.search(Z, 1)[1].ravel()


def _loo_weights(blocks, L, y):
    classes, counts = np.unique(y, return_counts=True)
    if counts.max() < 2:
        return None
    ci = np.searchsorted(classes, y)
    scores = []
    for B in blocks:
        Z = _unit(B[L])
        sums = np.stack([Z[y == c].sum(0) for c in classes])
        dots = Z @ sums.T
        sq = (sums ** 2).sum(1)
        norms = np.sqrt(np.maximum(np.broadcast_to(sq, dots.shape).copy(), 1e-12))
        own = np.arange(len(L))
        dots[own, ci] -= 1.0
        norms[own, ci] = np.sqrt(np.maximum(sq[ci] - 2 * (dots[own, ci] + 1.0) + 1.0, 1e-12))
        sim = dots / norms
        sim[own, ci] = np.where(counts[ci] > 1, sim[own, ci], -np.inf)
        scores.append(float((np.argmax(sim, 1) == ci).mean()))
    w = np.maximum(np.asarray(scores) - 1.0 / len(classes), 0) ** 2 + 1e-4
    return w / w.sum()


def coarsen(data, train_mask, size, seed, **opts):
    from sklearn.decomposition import TruncatedSVD
    o = dict(D, **opts)
    n = data.num_nodes
    C = int(data.y.max()) + 1
    yk = np.where(train_mask.numpy(), data.y.numpy(), -1)
    L = np.where(yk >= 0)[0]
    info = {}
    X = data.x
    Xs = sp.csr_matrix(X.numpy()) if (X != 0).float().mean() < 0.2 else X.numpy()
    Z0 = TruncatedSVD(n_components=min(o["dim"], X.shape[1] - 1), algorithm="randomized", n_iter=4, random_state=seed).fit_transform(Xs)
    r, c = data.edge_index[0].numpy(), data.edge_index[1].numpy()
    A = sp.csr_matrix((np.ones(len(r)), (r, c)), shape=(n, n))
    A = ((A + A.T) > 0).astype(np.float64)
    A.setdiag(0); A.eliminate_zeros()
    deg = np.maximum(np.asarray(A.sum(1)).ravel(), 1.0)
    Dm = sp.diags(1.0 / deg)
    Ah = sp.diags(1 / np.sqrt(deg + 1)) @ (A + sp.eye(n)) @ sp.diags(1 / np.sqrt(deg + 1))
    B1 = Ah @ Z0; B2 = Ah @ B1
    blocks = [Z0, B1, B2]
    w = _loo_weights(blocks, L, yk[L])
    if w is None:
        w = np.ones(3) / 3
    info["block_w"] = [round(float(x), 3) for x in w]
    E = np.hstack([np.sqrt(wb) * _unit(B) for wb, B in zip(w, blocks)])
    # 2. initial beliefs: cosine nearest class mean
    Eu = _unit(E)
    mu = np.zeros((C, E.shape[1]))
    for k in range(C):
        idx = L[yk[L] == k]
        if len(idx):
            mu[k] = Eu[idx].mean(0)
    P0 = _softmax((Eu @ _unit(mu).T) / o["tau"])
    onehot = np.zeros((len(L), C)); onehot[np.arange(len(L)), yk[L]] = 1
    P0[L] = o["lam"] * onehot + (1 - o["lam"]) * P0[L]
    # 3. compatibility refinement
    P = P0.copy()
    if o["use_compat"]:
        for _ in range(o["rounds"]):
            Hm = P.T @ (A @ P) + 1e-3
            Hm = Hm / Hm.sum(1, keepdims=True)
            Q = Dm @ (A @ P)
            P = _softmax(np.log(P0 + 1e-9) + o["beta"] * Q @ np.log(Hm).T * np.minimum(deg, o["cap"])[:, None])
        info["compat_diag"] = round(float(np.trace(Hm) / C), 3)
    Q = Dm @ (A @ P)
    # 4. signature and clustering
    parts = [_unit(E)] + ([P, Q] if o["use_profile"] else [])
    S = np.hstack(parts)
    g = _kmeans(S, size, seed, o["kmeans_iter"])
    _, g = np.unique(g, return_inverse=True)
    K = g.max() + 1
    # 5. soft labels for every super-node
    wt = np.ones(n); wt[L] = o["w_lab"]
    Pm = sp.csr_matrix((wt, (np.arange(n), g)), shape=(n, K))
    Ys = np.asarray(Pm.T @ P) / np.asarray(Pm.sum(0)).ravel()[:, None]
    conf = Ys.max(1)
    if o["label_mode"] in ("hard", "mixed"):
        # super-nodes that contain real training labels: one-hot majority of those labels, full weight
        Yt = np.zeros((K, C)); np.add.at(Yt, (g[L], yk[L]), 1.0)
        has = Yt.sum(1) > 0
        hard = np.zeros((K, C)); hard[has, Yt[has].argmax(1)] = 1.0
        if o["label_mode"] == "hard":
            Ys, conf = hard, has.astype(float)
        else:
            Ys = np.where(has[:, None], hard, Ys)
            conf = np.where(has, 1.0, o["mix"] * conf ** 2)
    # 6. super-edges, top-t per super-node
    Pb = sp.csr_matrix((np.ones(n), (np.arange(n), g)), shape=(n, K))
    W = (Pb.T @ A @ Pb).tocsr(); W.setdiag(0); W.eliminate_zeros()
    t = o["top_edges"]; rows, cols, vals = [], [], []
    for i in range(K):
        s_, e_ = W.indptr[i], W.indptr[i + 1]
        if e_ == s_:
            continue
        idx = np.arange(s_, e_)
        if e_ - s_ > t:
            idx = idx[np.argpartition(-W.data[s_:e_], t)[:t]]
        rows.append(np.full(len(idx), i)); cols.append(W.indices[idx]); vals.append(W.data[idx])
    if rows:
        Ws = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(K, K))
        W = Ws.maximum(Ws.T).tocoo()
    else:
        W = W.tocoo()
    cnt = np.asarray(Pb.sum(0)).ravel()
    xs = torch.tensor(np.asarray(Pb.T @ X.numpy()) / cnt[:, None], dtype=torch.float32)
    ei = torch.tensor(np.stack([W.row, W.col]), dtype=torch.long)
    ew = torch.tensor(W.data, dtype=torch.float32)
    info.update(super_nodes=int(K), super_edges=int(ei.shape[1]), mean_conf=round(float(conf.mean()), 3),
                belief_acc_unlabelled=None)
    # diagnostic only (uses true labels, never used by the method): accuracy of beliefs on unlabelled nodes
    U = np.setdiff1d(np.arange(n), L)
    info["belief_acc_unlabelled"] = round(float((P[U].argmax(1) == data.y.numpy()[U]).mean()), 3)
    return xs, ei, ew, torch.tensor(Ys, dtype=torch.float32), torch.tensor(conf, dtype=torch.float32), info
