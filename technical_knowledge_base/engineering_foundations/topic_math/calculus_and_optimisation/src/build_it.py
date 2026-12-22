# The code printed in the lesson. Its real output is out/blocks.json; check_numbers.py compares both with the page.
# --- 1
import numpy as np

X = np.array([[2, 1]] * 4 + [[0, 1]] * 4, float)         # "cat dog cat" four times, "dog" four times
Y = np.eye(3)[[0, 1, 2, 2, 0, 0, 1, 2]]                  # the word that came: 0 cat, 1 dog, 2 sat
W = np.array([[1, 0], [0, 1], [1, -2]], float)

def loss_and_gradient(W):
    s = X @ W.T                                          # one row of three scores per example
    q = np.exp(s) / np.exp(s).sum(1, keepdims=True)
    return -np.log((q * Y).sum(1)).mean(), (q - Y).T @ X / 8

def hessian(W, d=1e-5):
    columns = []
    for k in range(6):                                   # nudge one weight, read all six slopes
        nudge = np.zeros(6)
        nudge[k] = d
        nudge = nudge.reshape(3, 2)
        change = loss_and_gradient(W + nudge)[1] - loss_and_gradient(W - nudge)[1]
        columns.append(change.ravel() / (2 * d))
    return np.array(columns).T

curvatures = np.linalg.eigvalsh(hessian(W))   # of a symmetric table, smallest first
print(curvatures.round(3), "limit", (2 / curvatures[-1]).round(3))
# --- 2
def descend(step, updates):
    w = W.copy()
    for _ in range(updates):
        w = w - step * loss_and_gradient(w)[1]
    return w

best = descend(1.0, 20_000)
curvatures = np.linalg.eigvalsh(hessian(best))
print(loss_and_gradient(best)[0].round(6), curvatures.round(3) + 0)  # + 0: no "-0."
print("limit", (2 / curvatures[-1]).round(4))

for step in (2.0, 2.06, 2.065, 2.07, 2.5):
    print(step, *(f"{loss_and_gradient(descend(step, n))[0]:.6f}" for n in (1_000, 20_000, 20_001)))
# --- 3
import torch

def torch_loss(w):
    return torch.nn.functional.cross_entropy(torch.tensor(X) @ w.T, torch.tensor(Y).argmax(1))

theirs = torch.autograd.functional.hessian(torch_loss, torch.tensor(W)).reshape(6, 6)
print(abs(theirs.numpy() - hessian(W)).max() < 1e-9)
# --- 4
def hvp(loss, weights, v):
    """Hessian times v, for v a list of tables shaped like the weights."""
    g = torch.autograd.grad(loss(weights), weights, create_graph=True)
    slope_along_v = sum((a * b).sum() for a, b in zip(g, v))
    return torch.autograd.grad(slope_along_v, weights)

w = torch.tensor(W, requires_grad=True)
v = torch.arange(6.).double().reshape(3, 2)              # any direction will do
print(hvp(lambda ws: torch_loss(ws[0]), [w], [v])[0].flatten().numpy().round(6))
print((hessian(W) @ v.flatten().numpy()).round(6))
# --- 5
from grown import tables, loss_on                        # the trained model; its mean loss on n places

def largest_curvature(loss, weights, steps=20, seed=0):
    torch.manual_seed(seed)
    v = [torch.randn_like(w) for w in weights]
    for k in range(steps):
        length = sum((a * a).sum() for a in v) ** 0.5
        v = [a / length for a in v]
        Hv = hvp(loss, weights, v)
        curvature = sum((a * b).sum() for a, b in zip(v, Hv)).item()
        if k in (0, 1, 4, 9, 17, 18, 19):
            print(f"{k + 1:3}  {curvature:.4f}")
        v = Hv
    return curvature

weights = tables()
print(sum(w.numel() for w in weights), "weights")
top = largest_curvature(loss_on(20_000), weights)
print("limit", round(2 / top, 2))
