"""Probes for lesson 2 (features as directions). Plain PyTorch, CPU, deterministic.

Every probe here is trained on frozen activations X (n x d, float32) with integer labels y (n,), classes 0..K-1.
- fit_linear: multinomial logistic regression (the linear probe), L2 penalty, full-batch L-BFGS.
- fit_mlp: one hidden ReLU layer (the MLP probe), Adam, full batch, a fixed number of steps.
- fit_dim: difference-in-means (class means minus the overall mean; no training).
- erase_basis / project_out: the subspace spanned by a probe's class directions, and its removal.
Features are centred with the training mean only (never the test mean); no scaling, so probe directions live in the
model's own coordinates and can be projected out of the real residual stream.
"""
import os
import numpy as np
import torch

DEV = os.environ.get("IT2_DEVICE", "cpu")  # MLP probes run on "cuda" under a GPU lock; linear probes and DIM always on CPU

torch.set_num_threads(4)


def _t(a, dtype=torch.float32):
    return torch.as_tensor(np.asarray(a), dtype=dtype)


class Linear:
    """p(class | x) = softmax(W (x - mu) + b). W is K x d: row c is class c's direction."""
    def __init__(self, W, b, mu):
        self.W, self.b, self.mu = W, b, mu

    def logits(self, X):
        return (_t(X) - self.mu) @ self.W.T + self.b

    def predict(self, X):
        return self.logits(X).argmax(1).numpy()


def fit_linear(X, y, K, l2=1e-3, iters=200, seed=0):
    """Multinomial logistic regression. Loss = mean cross-entropy + l2 * ||W||^2."""
    torch.manual_seed(seed)
    X, y = _t(X), torch.as_tensor(np.asarray(y), dtype=torch.long)
    mu = X.mean(0)
    Xc = X - mu
    W = torch.zeros(K, X.shape[1], requires_grad=True)
    b = torch.zeros(K, requires_grad=True)
    opt = torch.optim.LBFGS([W, b], lr=1, max_iter=iters, history_size=20, line_search_fn="strong_wolfe",
                            tolerance_grad=1e-9, tolerance_change=1e-12)

    def closure():
        opt.zero_grad()
        loss = torch.nn.functional.cross_entropy(Xc @ W.T + b, y) + l2 * (W * W).sum()
        loss.backward()
        return loss
    opt.step(closure)
    return Linear(W.detach(), b.detach(), mu)


class MLP:
    def __init__(self, net, mu):
        self.net, self.mu = net, mu

    def predict(self, X):
        with torch.no_grad():
            return self.net(_t(X) - self.mu).argmax(1).numpy()


def fit_mlp(X, y, K, hidden, steps=1500, lr=3e-3, wd=0.0, seed=0):
    """One hidden ReLU layer of `hidden` units, full-batch Adam for `steps` steps (long enough to fit the training set)."""
    torch.manual_seed(seed)
    X, y = _t(X), torch.as_tensor(np.asarray(y), dtype=torch.long)
    mu = X.mean(0)
    Xc = X - mu
    s = Xc.std() + 1e-8  # one global scale so Adam's step size suits any block's activation size
    Xc, y = Xc.to(DEV), y.to(DEV)
    net = torch.nn.Sequential(torch.nn.Linear(X.shape[1], hidden), torch.nn.ReLU(), torch.nn.Linear(hidden, K))
    net[0].weight.data /= s
    net = net.to(DEV)
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=wd)
    for _ in range(steps):
        opt.zero_grad()
        loss = torch.nn.functional.cross_entropy(net(Xc), y)
        loss.backward()
        opt.step()
    return MLP(net.cpu(), mu)


class DIM:
    """Difference in means: direction_c = mean of class c minus the mean of all training points.
    Predict the class whose direction has the largest dot product with (x - mu) minus half its squared length
    (that is the nearest class mean, written as dot products)."""
    def __init__(self, D, mu):
        self.D, self.mu = D, mu

    def scores(self, X):
        return (_t(X) - self.mu) @ self.D.T - 0.5 * (self.D * self.D).sum(1)

    def predict(self, X):
        return self.scores(X).argmax(1).numpy()


def fit_dim(X, y, K):
    X, y = _t(X), np.asarray(y)
    mu = X.mean(0)
    D = torch.stack([X[y == c].mean(0) - mu for c in range(K)])
    return DIM(D, mu)


def acc(model, X, y):
    return float((model.predict(X) == np.asarray(y)).mean())


def erase_basis(directions, tol=1e-6):
    """Orthonormal basis (d x r) of the span of the given directions (rows). K class directions of a softmax probe
    span at most K-1 dimensions that matter once centred, so we centre the rows first."""
    A = _t(directions).double()
    A = A - A.mean(0, keepdim=True)
    U, S, Vh = torch.linalg.svd(A, full_matrices=False)
    r = int((S > tol * S.max()).sum())
    return Vh[:r].T.float()  # d x r


def project_out(X, Q, mu=None):
    """Remove the component of X (around mu, if given) that lies in span(Q): x - Q Q^T (x - mu)."""
    X = _t(X)
    Z = X - (mu if mu is not None else 0)
    return X - (Z @ Q) @ Q.T


def random_basis(d, r, seed):
    g = torch.Generator().manual_seed(seed)
    Q, _ = torch.linalg.qr(torch.randn(d, r, generator=g, dtype=torch.float64))
    return Q.float()


def group_folds(groups, k=5, seed=0):
    """Folds by group (by person): every person's rows are all in train or all in test."""
    u = np.unique(groups)
    rng = np.random.default_rng(seed)
    rng.shuffle(u)
    parts = np.array_split(u, k)
    for p in parts:
        te = np.isin(groups, p)
        yield ~te, te
