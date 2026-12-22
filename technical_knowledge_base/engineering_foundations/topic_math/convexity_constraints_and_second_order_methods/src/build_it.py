# --- 1
import numpy as np
X = np.array([[2, 1]] * 4 + [[0, 1]] * 4, float)       # what was heard, eight examples
Y = np.eye(3)[[0, 1, 2, 2, 0, 0, 1, 2]]                # the word that came: 0 cat, 1 dog, 2 sat

def last_step(scores):                                  # mean loss, and its slopes for the scores
    # subtracting the largest score changes no probability and keeps e^score from overflowing
    e = np.exp(scores - scores.max(1, keepdims=True)); q = e / e.sum(1, keepdims=True)
    return -np.log((q * Y).sum(1)).mean(), (q - Y) / 8

def one_layer(W):
    loss, G = last_step(X @ W.T)
    return loss, G.T @ X

def two_layers(W1, W2):
    a = X @ W1.T; h = np.maximum(a, 0)
    loss, G = last_step(h @ W2.T)
    return loss, ((G @ W2) * (a > 0)).T @ X, G.T @ h

ends = {'one layer': [], 'two layers': []}
for seed in range(100):
    draw = np.random.default_rng(seed)
    W = draw.normal(size=(3, 2))
    for _ in range(20000): W = W - 0.5 * one_layer(W)[1]
    ends['one layer'].append(round(float(one_layer(W)[0]), 3))
    draw = np.random.default_rng(seed)
    W1, W2 = draw.normal(size=(3, 2)), draw.normal(size=(3, 3))
    for _ in range(20000):
        _, g1, g2 = two_layers(W1, W2); W1, W2 = W1 - 0.5 * g1, W2 - 0.5 * g2
    ends['two layers'].append(round(float(two_layers(W1, W2)[0]), 3))
for name, e in ends.items(): print(name, {v: e.count(v) for v in sorted(set(e))})
# --- 2
A = np.array([[2, 1], [0, 1], [1, 0]], float)           # three phrases: cats, dogs
y = np.array([1.8, 0.4, 0.4])                           # seconds each one took

def best(price):                                        # the ridge answer of lesson 7
    return np.linalg.solve(A.T @ A + price * np.eye(2), A.T @ y)

def best_within(limit):                                 # smallest error with w1^2 + w2^2 <= limit
    if best(0) @ best(0) <= limit: return best(0), 0.0  # the limit does not bind
    low, high = 0.0, 1e6
    for _ in range(100):                                # a higher price gives shorter weights
        middle = (low + high) / 2
        if best(middle) @ best(middle) > limit: low = middle
        else: high = middle
    return best(high), high

error = lambda w: ((A @ w - y) ** 2).sum()
for limit in (0.2, 0.4, 0.6, 1.0):
    w, price = best_within(limit)
    gain = (error(w) - error(best_within(limit + 1e-6)[0])) / 1e-6
    print(f'limit {limit}: w {w.round(3)}, error {error(w):.4f}, price {price:.3f}, measured {gain:.3f}')
# --- 3
def hessian(W, d=1e-5):                                 # lesson 10: nudge each weight, watch the slopes
    H = np.zeros((6, 6))
    for j in range(6):
        D = np.zeros(6); D[j] = d; D = D.reshape(3, 2)
        H[:, j] = ((one_layer(W + D)[1] - one_layer(W - D)[1]) / (2 * d)).ravel()
    return H

def newton(W, updates, halve):
    losses = [one_layer(W)[0]]
    for _ in range(updates):
        g = one_layer(W)[1].ravel()
        jump = np.linalg.solve(hessian(W) + 1e-6 * np.eye(6), -g).reshape(3, 2)
        size = 1.0
        while halve and size > 1e-6 and one_layer(W + size * jump)[0] > losses[-1] + 1e-12: size /= 2
        W = W + size * jump
        losses.append(one_layer(W)[0])
    return W, losses

W0 = np.array([[1, 0], [0, 1], [1, -2]], float)         # the weights of lesson 0
show = lambda losses: ' '.join(f'{v:.6f}' for v in losses)
print('full jumps      ', show(newton(W0, 2, False)[1]))
print('one update first', show(newton(W0 - 1.0 * one_layer(W0)[1], 4, False)[1]))
print('with halving    ', show(newton(W0, 4, True)[1]))
# --- 4
import torch
import torch.nn.functional as F
tX, words = torch.tensor(X), torch.tensor(Y).argmax(1)
loss = lambda W: F.cross_entropy(tX @ W.T, words)
H = torch.autograd.functional.hessian(loss, torch.tensor(W0)).reshape(6, 6)
print('largest difference between the Hessians:', f'{abs(H.numpy() - hessian(W0)).max():.0e}')

W = torch.tensor(W0, requires_grad=True)
optimiser = torch.optim.LBFGS([W], max_iter=10, line_search_fn='strong_wolfe')   # with its own line search
seen = []                                               # the loss at every place where a gradient was computed
def closure():
    optimiser.zero_grad(); value = loss(W); value.backward(); seen.append(value.item()); return value
optimiser.step(closure)
print('updates:', optimiser.state[W]['n_iter'], ' gradients:', len(seen))
print(' '.join(f'{v:.6f}' for v in seen))
