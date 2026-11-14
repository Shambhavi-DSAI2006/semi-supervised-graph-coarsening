"""GCN and GraphSAGE written with sparse matrix products; the same functions as PyG's
GCNConv (self-loops of weight 1, symmetric normalisation) and SAGEConv (mean aggregation,
root weight), checked numerically against them in LOG.md. Used only for speed."""
import torch
import torch.nn.functional as F
from torch_geometric.utils import add_remaining_self_loops, degree


def gcn_adj(ei, ew, n):
    ew = torch.ones(ei.shape[1]) if ew is None else ew.float()
    ei, ew = add_remaining_self_loops(ei, ew, 1.0, n)
    deg = torch.zeros(n).scatter_add_(0, ei[1], ew)
    dis = deg.pow(-0.5); dis[torch.isinf(dis)] = 0
    w = dis[ei[0]] * ew * dis[ei[1]]
    return torch.sparse_coo_tensor(torch.stack([ei[1], ei[0]]), w, (n, n)).coalesce().to_sparse_csr()


def mean_adj(ei, n):
    deg = degree(ei[1], n).clamp(min=1)
    w = 1.0 / deg[ei[1]]
    return torch.sparse_coo_tensor(torch.stack([ei[1], ei[0]]), w, (n, n)).coalesce().to_sparse_csr()


def prep(kind, x, ei, ew):
    """Operator(s) and input for a graph; x becomes sparse CSR when it is mostly zeros."""
    n = x.shape[0]
    ops = gcn_adj(ei, ew, n) if kind == "gcn" else mean_adj(ei, n)
    if x.is_sparse_csr or (x != 0).float().mean() < 0.2:
        x = x if x.is_sparse_csr else x.to_sparse_csr()
    return ops, x


def mm(a, b):
    return a @ b


class GNN(torch.nn.Module):
    def __init__(self, kind, n_in, n_out, hidden, dropout):
        super().__init__()
        self.kind, self.dropout = kind, dropout
        self.l1 = torch.nn.Linear(n_in, hidden, bias=(kind != "gcn"))
        self.l2 = torch.nn.Linear(hidden, n_out, bias=(kind != "gcn"))
        if kind == "gcn":
            self.b1 = torch.nn.Parameter(torch.zeros(hidden)); self.b2 = torch.nn.Parameter(torch.zeros(n_out))
            torch.nn.init.xavier_uniform_(self.l1.weight); torch.nn.init.xavier_uniform_(self.l2.weight)
        else:
            self.r1 = torch.nn.Linear(n_in, hidden, bias=False); self.r2 = torch.nn.Linear(hidden, n_out, bias=False)

    def _layer(self, A, x, lin, i):
        xw = mm(x, lin.weight.t())
        if self.kind == "gcn":
            return A @ xw + (self.b1 if i == 1 else self.b2)
        root = self.r1 if i == 1 else self.r2
        return A @ xw + lin.bias + mm(x, root.weight.t())

    def forward(self, A, x):
        h = F.dropout(F.relu(self._layer(A, x, self.l1, 1)), self.dropout, self.training)
        return self._layer(A, h, self.l2, 2)
