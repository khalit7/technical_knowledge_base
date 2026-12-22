# The code printed in the section "Build it". Its real output is out/blocks.json; check_numbers.py compares both with the page.
# --- 1
import numpy as np
import torch

def fit(X, y, alpha=0):
    """Least squares; alpha above 0 makes it ridge."""
    return np.linalg.solve(X.T @ X + alpha * np.eye(X.shape[1]), X.T @ y)

X = np.array([[2., 1.], [0., 1.], [1., 0.]])
y = np.array([1.8, 0.4, 0.4])
w = fit(X, y)
print(w.round(3), (y - X @ w).round(3))
print(abs(X.T @ (y - X @ w)).max() < 1e-12)              # the error is perpendicular to both columns

print(np.linalg.lstsq(X, y)[0].round(3))                 # NumPy's own least squares
v = torch.tensor(w, requires_grad=True)
((torch.tensor(X) @ v - torch.tensor(y)) ** 2).sum().backward()
print(v.grad.abs().max().item() < 1e-12)                 # autograd: both slopes are 0
# --- 2
from grown import E, W1, W2, words, places, loss

def look_up(last_four):
    return E[last_four].reshape(-1, 128)
def grown_model(inputs):
    return np.maximum(inputs @ W1.T, 0) @ W2.T            # 2,000 scores per place

X = look_up(places('train', 100_000)[0])
scores = grown_model(X)
copy = fit(X, scores)                                     # one column of 128 weights per word
theirs = torch.linalg.lstsq(torch.tensor(X), torch.tensor(scores)).solution.numpy()
print(X.shape, copy.shape, abs(copy - theirs).max() < 1e-9)

last_four, came = places('held', 50_000)                  # places it has not seen
new = look_up(last_four)
dog = words.index('dog')
miss = new @ copy[:, dog] - grown_model(new)[:, dog]
print(grown_model(new)[:, dog].std().round(2), np.sqrt((miss ** 2).mean()).round(2))
print(loss(grown_model(new), came).round(3), loss(new @ copy, came).round(3))
# --- 3
few = np.random.default_rng(0).permutation(100_000)[:140]
for alpha in (0, 1, 10, 100, 1000):
    w = fit(X[few], scores[few, dog], alpha)
    miss = new @ w - grown_model(new)[:, dog]
    print(f"{alpha:5}  length {np.sqrt(w @ w):5.2f}  miss {np.sqrt((miss ** 2).mean()):.2f}")
