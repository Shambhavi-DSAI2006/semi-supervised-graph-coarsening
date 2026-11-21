"""Soft-label trainer: same models and settings as Stage 7's trainer S, but every super-node
contributes cross-entropy against its soft label, weighted by its confidence."""
import os, sys
import torch, torch.nn.functional as F
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stage7"))
import common as C, fastgnn as Fg


def fit_soft(kind, x, ei, ew, Ys, conf, data, seed, epochs=200, eval_every=5):
    torch.manual_seed(seed)
    model = Fg.GNN(kind, x.shape[1], int(data.y.max()) + 1, 64, 0.5)
    opt = torch.optim.Adam(model.parameters(), lr=0.01, weight_decay=5e-4)
    A, xs = Fg.prep(kind, x, ei, ew)
    Ao, xo = C._orig_ops(data, kind)
    wn = conf / conf.sum()
    best = dict(val=-1.0, test=None, epoch=None)
    for epoch in range(1, epochs + 1):
        model.train(); opt.zero_grad()
        logp = F.log_softmax(model(A, xs), 1)
        (-(wn[:, None] * Ys * logp).sum()).backward(); opt.step()
        if epoch % eval_every: continue
        model.eval()
        with torch.no_grad():
            pred = model(Ao, xo).argmax(1)
        val = (pred[data.val_mask] == data.y[data.val_mask]).float().mean().item()
        if val > best["val"]:
            best = dict(val=val, epoch=epoch, test=(pred[data.test_mask] == data.y[data.test_mask]).float().mean().item())
    return best
