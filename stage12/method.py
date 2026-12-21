"""Stage 12 method: Stage 11 method (M11) plus a shared-basis embedding option (speed fix).
Stage 11 method (development copy of the Stage 8 method; new options default to Stage 8 behaviour).
Stage 8 method (working name LAC: Label-Anchored, edge-reweighted, eigen-cheap Coarsening).

Each part answers a failure measured in Stages 2-7:
  1. Random projection of features (no PCA on huge dense matrices)        -> time/memory (Stage 7: PCA on CS cost 24 s, 2.9 GB)
  2. Edge reweighting from neighbour similarity                           -> dense graphs (Stage 2b), noisy/heterophilous edges
  3. Ego, 1-hop, 2-hop features kept as separate blocks                    -> heterophily (GCN-style mixing failed on Roman-empire)
  4. Cheap eigenspace: block power iteration on the reweighted operator    -> structure without a Laplacian eigendecomposition
  5. Block weights chosen from the few labels (leave-one-out)              -> one method that adapts per graph
  6. Label anchors: training nodes never share a super-node with another
     class, and they get their own budget                                  -> no training label outvoted (Stages 4, 7)
  7. Super-edges sparsified to the strongest few per super-node            -> no over-smoothing on dense graphs (Stage 2b), less memory
"""
import numpy as np
import scipy.sparse as sp
import torch

DEFAULTS = dict(dim=64, eig=32, eig_steps=8, eps=0.05, top_edges=10, anchor_share=0.5,
                reweight=True, use_eig=False, anchors=True, sparsify=True, learn_weights=True, kmeans_iter=20,
                anchor_cap="half", single_label_anchors=False, noise_filter=False, weights=None, embed="svd_first", hp_block=False, op_select=False, rsvd_iter=4, reduce_dim=None, fast_orth=False)


def _rsvd_op(X, S, hops, d, seed, n_iter=4, over=10, fast=False):
    """Randomized SVD of S^hops X using only products with X, X^T and S (X may be sparse):
    the smoothed n x F matrix is never formed, so memory is O(n d) and time O((nnz(X) + hops nnz(S)) d)."""
    rng = np.random.default_rng(seed)
    def fwd(M):                                  # (S^h X) M
        Y = X @ M
        for _ in range(hops): Y = S @ Y
        return np.asarray(Y)
    def bwd(Q):                                  # (S^h X)^T Q  (S symmetric)
        Y = Q
        for _ in range(hops): Y = S @ Y
        return np.asarray(X.T @ Y)
    orth = (lambda Y: _orth(Y)) if fast else (lambda Y: np.linalg.qr(Y)[0])   # fast: Cholesky-QR inside the power iterations
    Q = orth(fwd(rng.standard_normal((X.shape[1], d + over))))
    for _ in range(n_iter):
        Q2 = orth(bwd(Q)); Q = orth(fwd(Q2))
    Q, _ = np.linalg.qr(Q)                       # exact orthonormal basis for the final projection
    Ub, sv, _ = np.linalg.svd(bwd(Q).T, full_matrices=False)
    return (Q @ Ub[:, :d]) * sv[:d]


def _orth(Y):
    """Cholesky-QR orthonormalisation (as in standard randomized SVD); falls back to QR if ill-conditioned."""
    G = Y.T @ Y
    try:
        R = np.linalg.cholesky(G + 1e-10 * np.trace(G) / G.shape[0] * np.eye(G.shape[0])).T
        return np.linalg.solve(R.T, Y.T).T
    except np.linalg.LinAlgError:
        return np.linalg.qr(Y)[0]


def _shared_views(X, S, d, seed, n_iter=4, over=10, hp=True):
    """One randomized range finder for the row-stacked views K = [X; S X; S^2 X; (I - S) X] (all share the feature space).
    Each pass needs ONE product with X (or X^T) plus a few sparse products with S; no n x F matrix is formed.
    Returns the per-view embeddings (S^h X) V_h with V_h the top-d right singular vectors of each view inside the shared basis."""
    rng = np.random.default_rng(seed)
    def views(Y0):                               # Y0 = X M  ->  [X M, S X M, S^2 X M, (I - S) X M]
        Y1 = S @ Y0; Y2 = S @ Y1
        out = [Y0, Y1, Y2] + ([Y0 - Y1] if hp else [])
        return [np.asarray(y) for y in out]
    def bwd(Qs):                                 # K^T Q = X^T (Q0 + S Q1 + S^2 Q2 + (I - S) Q3)
        T = Qs[0] + S @ Qs[1] + S @ (S @ Qs[2])
        if hp: T = T + Qs[3] - S @ Qs[3]
        return np.asarray(X.T @ np.asarray(T))
    p = d + over
    W = rng.standard_normal((X.shape[1], p))
    for _ in range(n_iter):
        Qs = [_orth(v) for v in views(np.asarray(X @ W))]
        W = _orth(bwd(Qs))                       # F x p orthonormal basis of the shared right space
    Ys = views(np.asarray(X @ W))                # each view projected on the shared basis: n x p
    out = []
    for Y in Ys:                                 # best rank-d approximation of each view within the basis
        Q, R = np.linalg.qr(Y); Ub, sv, _ = np.linalg.svd(R, full_matrices=False)
        out.append((Q @ Ub[:, :d]) * sv[:d])
    return out


def _adj(ei, n, w=None):
    r, c = ei[0].numpy(), ei[1].numpy()
    w = np.ones(len(r)) if w is None else w
    A = sp.csr_matrix((w, (r, c)), shape=(n, n))
    A = A.maximum(A.T) if w is not None else A
    A.setdiag(0); A.eliminate_zeros()
    return A


def _norm(A):
    A = A + sp.eye(A.shape[0])
    d = np.asarray(A.sum(1)).ravel()
    dis = 1.0 / np.sqrt(np.maximum(d, 1e-12))
    return sp.diags(dis) @ A @ sp.diags(dis)


def _unit(M):
    return M / np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-12)


def _kmeans(Z, k, seed, niter):
    import faiss
    Z = np.ascontiguousarray(Z, dtype=np.float32)
    if k >= len(Z):
        return np.arange(len(Z))
    km = faiss.Kmeans(Z.shape[1], k, niter=niter, seed=seed, verbose=False, min_points_per_centroid=1, max_points_per_centroid=10 ** 9)
    km.train(Z)
    return km.index.search(Z, 1)[1].ravel()


def _feature_homophily(A, Z, rng, m=20000):
    """Label-free check: are linked nodes more similar in features than random pairs? (0 = no, 1 = fully)."""
    r, c = A.nonzero()
    zu = _unit(Z)
    if len(r) > m:
        i = rng.choice(len(r), m, replace=False); r, c = r[i], c[i]
    e = float((zu[r] * zu[c]).sum(1).mean())
    a, b = rng.integers(0, len(zu), m), rng.integers(0, len(zu), m)
    rnd = float((zu[a] * zu[b]).sum(1).mean())
    return float(np.clip((e - rnd) / max(1 - rnd, 1e-6), 0, 1))


def _block_weights(blocks, yk):
    """Leave-one-out nearest-class-mean accuracy of each block on the labelled nodes.
    Needs >= 2 labels in some class; otherwise equal weights."""
    L = np.where(yk >= 0)[0]
    y = yk[L]
    classes, counts = np.unique(y, return_counts=True)
    if counts.max() < 2:
        return np.ones(len(blocks)) / len(blocks), None
    scores = []
    ci = np.searchsorted(classes, y)
    for B in blocks:                     # vectorised leave-one-out nearest class mean (cosine)
        Z = _unit(B[L])
        sums = np.stack([Z[y == c].sum(0) for c in classes])          # C x d
        dots = Z @ sums.T                                              # |L| x C
        sq = (sums ** 2).sum(1)                                        # C
        norms = np.sqrt(np.maximum(np.broadcast_to(sq, dots.shape).copy(), 1e-12))
        own = np.arange(len(L))
        dots[own, ci] -= 1.0                                           # remove itself (unit vectors)
        norms[own, ci] = np.sqrt(np.maximum(sq[ci] - 2 * (dots[own, ci] + 1.0) + 1.0, 1e-12))
        sim = dots / norms
        sim[own, ci] = np.where(counts[ci] > 1, sim[own, ci], -np.inf)  # class with no other member
        scores.append(float((np.argmax(sim, 1) == ci).mean()))
    s = np.asarray(scores)
    chance = 1.0 / len(classes)
    w = np.maximum(s - chance, 0) ** 2 + 1e-4
    return w / w.sum(), s


def coarsen(data, train_mask, size, seed, **opts):
    o = dict(DEFAULTS, **opts)
    rng = np.random.default_rng(seed)
    n = data.num_nodes
    yk = np.where(train_mask.numpy(), data.y.numpy(), -1)
    info = {}
    # 1. compact features: randomized truncated SVD of X (sparse-friendly; no dense PCA of smoothed features)
    from sklearn.decomposition import TruncatedSVD
    X = data.x
    dens = float(torch.count_nonzero(X)) / X.numel()                 # no n x F float copy
    if dens < 0.2:
        nz = torch.nonzero(X, as_tuple=True)
        Xs = sp.csr_matrix((X[nz].numpy(), (nz[0].numpy(), nz[1].numpy())), shape=tuple(X.shape)); del nz
    else:
        Xs = X.numpy()
    d = min(o["dim"], X.shape[1] - 1)
    Z0 = (TruncatedSVD(n_components=d, algorithm="randomized", n_iter=4, random_state=seed).fit_transform(Xs)
          if (o["embed"] not in ("op_svd", "shared_svd") or o["reweight"]) else None)            # only needed for reweighting / the Stage 8 embedding
    A = _adj(data.edge_index, n)
    # 2. edge reweighting by similarity of endpoints and of their neighbourhoods
    if o["reweight"]:
        r, c = A.nonzero()
        zu = _unit(Z0)
        deg = np.maximum(np.asarray(A.sum(1)).ravel(), 1)
        M = _unit(np.asarray(A @ Z0) / deg[:, None])
        sim = 0.5 * ((zu[r] * zu[c]).sum(1) + (M[r] * M[c]).sum(1))
        w = np.maximum(sim, 0) + o["eps"]
        Aw = sp.csr_matrix((w, (r, c)), shape=(n, n))
        info["mean_edge_weight"] = float(w.mean())
    else:
        Aw = A
    S = _norm(Aw)
    # 3. multi-scale blocks, ego kept separate
    extra = []
    if o["embed"] == "op_svd":             # randomized SVD of S^h X (h = 0, 1, 2) without forming S^h X
        def _blocks(Sop):
            ff = o["fast_orth"]
            bl = [_rsvd_op(Xs, sp.eye(n, format="csr"), 0, d, seed, o["rsvd_iter"], fast=ff), _rsvd_op(Xs, Sop, 1, d, seed, o["rsvd_iter"], fast=ff),
                  _rsvd_op(Xs, Sop, 2, d, seed, o["rsvd_iter"], fast=ff)]
            if o["hp_block"]:                 # high-pass: own features minus neighbourhood average, (I - S) X
                bl.append(_rsvd_op(Xs, (sp.eye(n, format="csr") - Sop).tocsr(), 1, d, seed, o["rsvd_iter"], fast=o["fast_orth"]))
            return bl
        blk = _blocks(S)
        Z0, B1, B2 = blk[0], blk[1], blk[2]; extra = blk[3:]
    elif o["embed"] == "shared_svd":       # speed fix: one shared randomized basis for all views
        blk = _shared_views(Xs, S, d, seed, o["rsvd_iter"], hp=o["hp_block"])
        Z0, B1, B2 = blk[0], blk[1], blk[2]; extra = blk[3:]
    else:
        B1 = S @ Z0
        B2 = S @ B1
    blocks = [Z0, B1, B2] + extra
    # 4. cheap eigenspace: block power (subspace) iteration on S
    if o["use_eig"]:
        Q = rng.standard_normal((n, o["eig"]))
        for _ in range(o["eig_steps"]):
            Q, _ = np.linalg.qr(S @ Q)
        blocks.append(Q)
    # 5. block weights from the few labels
    h = _feature_homophily(A, Z0, rng)
    info["feature_homophily"] = round(h, 3)
    wts, sc = (_block_weights(blocks, yk) if o["learn_weights"] else (None, None))
    if o["weights"] is not None:
        wts, sc = np.asarray(o["weights"], float) / np.sum(o["weights"]), np.zeros(1)
    if sc is None:  # too few labels to judge (e.g. 1 per class): label-free weights from feature homophily
        hs = float(np.clip((h - 0.05) / 0.05, 0, 1))      # 0 below 0.05, 1 above 0.10 (constants set on dev seeds)
        smooth = np.asarray([0.1, 0.3, 0.6] + [0.0] * (len(blocks) - 3))
        ego = np.zeros(len(blocks)); ego[0] = 1.0
        wts = (1 - hs) * ego + hs * smooth + 1e-3
        wts = wts / wts.sum()
    info["block_weights"] = [round(float(x), 3) for x in wts]
    E = np.hstack([np.sqrt(wb) * _unit(B) for wb, B in zip(wts, blocks)])
    if o["reduce_dim"] and E.shape[1] > o["reduce_dim"]:   # optional: PCA of the weighted embedding before k-means
        from sklearn.utils.extmath import randomized_svd
        U_, s_, _ = randomized_svd(E - E.mean(0), o["reduce_dim"], n_iter=4, random_state=seed)
        E = U_ * s_
    # 6. seeded k-means: each labelled node (or class-pure group of them) is a fixed centre that
    #    pulls in similar unlabelled nodes; labelled nodes never join another centre
    L = np.where(yk >= 0)[0]
    U = np.where(yk < 0)[0]
    g = np.full(n, -1)
    few_ok = len(L) > 0 and (o["single_label_anchors"] or np.unique(yk[L], return_counts=True)[1].min() >= 2)
    info["anchors_used"] = bool(o["anchors"] and few_ok)
    if o["anchors"] and few_ok:
        cap = o["anchor_share"] * size if o["anchor_cap"] == "half" else size
        a = len(L) if len(L) <= cap else max(1, int(round(cap)))
        seeds = []                                        # list of index arrays, one per anchor
        if a >= len(L):
            seeds = [np.array([i]) for i in L]
        else:
            classes, counts = np.unique(yk[L], return_counts=True)
            if o["anchor_cap"] == "half":
                alloc = np.maximum(1, np.floor(a * counts / counts.sum()).astype(int))   # Stage 8 rule
            else:                                                                        # largest remainder, >= 1 per class, sums to max(a, #classes)
                q = a * counts / counts.sum(); alloc = np.maximum(1, np.floor(q).astype(int))
                for i in np.argsort(-(q - np.floor(q))):
                    if alloc.sum() >= a: break
                    if alloc[i] < counts[i]: alloc[i] += 1
                alloc = np.minimum(alloc, counts)
            for c, kc in zip(classes, alloc):
                Lc = L[yk[L] == c]
                lab = _kmeans(E[Lc], min(kc, len(Lc)), seed, o["kmeans_iter"])
                seeds += [Lc[lab == j] for j in np.unique(lab)]
        na = len(seeds)
        k_rest = size - na
        if k_rest < 1 or len(U) == 0:                      # whole budget used by anchors: assign the rest to the nearest anchor
            import faiss
            for j, sd in enumerate(seeds): g[sd] = j
            if len(U):
                cent = np.stack([E[sd].mean(0) for sd in seeds]).astype(np.float32)
                EU = np.ascontiguousarray(E[U], dtype=np.float32)
                seed_id = np.concatenate([np.full(len(sd), j) for j, sd in enumerate(seeds)]); seed_rows = E[np.concatenate(seeds)]
                for _ in range(o["kmeans_iter"] // 2):
                    idx = faiss.IndexFlatL2(cent.shape[1]); idx.add(cent)
                    asg = idx.search(EU, 1)[1].ravel()
                    ids = np.concatenate([seed_id, asg]); rows = np.vstack([seed_rows, EU])
                    sums = np.zeros((len(cent), rows.shape[1])); np.add.at(sums, ids, rows)
                    c_ = np.bincount(ids, minlength=len(cent)); ok = c_ > 0; cent[ok] = (sums[ok] / c_[ok, None]).astype(np.float32)
                g[U] = asg
            _, g = np.unique(g, return_inverse=True)
    if o["anchors"] and few_ok and k_rest < 1 or (o["anchors"] and few_ok and len(U) == 0):
        pass
    elif o["anchors"] and few_ok:
        init = _kmeans(E[U], min(k_rest, len(U)), seed, o["kmeans_iter"])
        cent = np.vstack([np.stack([E[sd].mean(0) for sd in seeds]),
                          np.stack([E[U][init == j].mean(0) for j in np.unique(init)])]).astype(np.float32)
        import faiss
        EU = np.ascontiguousarray(E[U], dtype=np.float32)
        seed_id = np.concatenate([np.full(len(sd), j) for j, sd in enumerate(seeds)])
        seed_rows = E[np.concatenate(seeds)]
        K0_ = len(cent)
        for _ in range(o["kmeans_iter"] // 2):
            idx = faiss.IndexFlatL2(cent.shape[1]); idx.add(cent)
            asg = idx.search(EU, 1)[1].ravel()
            ids = np.concatenate([seed_id, asg]); rows = np.vstack([seed_rows, EU])
            sums = np.zeros((K0_, rows.shape[1])); np.add.at(sums, ids, rows)
            cnt_ = np.bincount(ids, minlength=K0_)
            ok = cnt_ > 0
            cent[ok] = (sums[ok] / cnt_[ok, None]).astype(np.float32)
        for j, sd in enumerate(seeds):
            g[sd] = j
        g[U] = asg
        _, g = np.unique(g, return_inverse=True)
    else:
        lab = _kmeans(E, size, seed, o["kmeans_iter"])
        _, g = np.unique(lab, return_inverse=True)
    K = g.max() + 1
    info["super_nodes"] = int(K)
    # super-graph
    P = sp.csr_matrix((np.ones(n), (np.arange(n), g)), shape=(n, K))
    W = (P.T @ Aw @ P).tocoo()
    keep = W.row != W.col
    W = sp.csr_matrix((W.data[keep], (W.row[keep], W.col[keep])), shape=(K, K))
    # 7. sparsify: keep each super-node's strongest few super-edges (union, symmetric)
    if o["sparsify"]:
        t = o["top_edges"]
        rows, cols, vals = [], [], []
        for i in range(K):
            s, e = W.indptr[i], W.indptr[i + 1]
            if e - s == 0:
                continue
            idx = np.arange(s, e)
            if e - s > t:
                idx = idx[np.argpartition(-W.data[s:e], t)[:t]]
            rows.append(np.full(len(idx), i)); cols.append(W.indices[idx]); vals.append(W.data[idx])
        if rows:
            Ws = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(K, K))
            W = Ws.maximum(Ws.T)
    W = W.tocoo()
    cnt = np.asarray(P.sum(0)).ravel()
    PX = P.T @ Xs                                                          # sparse X: no dense float64 copy of n x F
    PX = PX.toarray() if sp.issparse(PX) else np.asarray(PX)
    xs = torch.tensor(PX / cnt[:, None], dtype=torch.float32)
    # labels: majority of training labels in each super-node (anchors are class-pure)
    yc = torch.full((K,), -1, dtype=torch.long)
    if len(L):
        pairs = np.stack([g[L], yk[L]], 1)
        uniq, c_ = np.unique(pairs, axis=0, return_counts=True)
        best = {}
        for (k_, cls), m in zip(uniq, c_):
            if m > best.get(k_, (0, -1))[0]:
                best[k_] = (m, cls)
        for k_, (_, cls) in best.items():
            yc[k_] = int(cls)
    ei = torch.tensor(np.stack([W.row, W.col]), dtype=torch.long)
    ew = torch.tensor(W.data, dtype=torch.float32)
    info["super_edges"] = int(ei.shape[1])
    info["labels_kept"] = int((yc >= 0).sum())
    return xs, ei, ew, yc, info
