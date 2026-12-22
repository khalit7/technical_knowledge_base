"""The code printed in the lesson, block by block (split at '# --- N'). Prints the output shown on the page:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B build_it.py > out/build_it.txt     (inside src/)"""
# --- 1
import numpy as np

# G holds the slopes arriving at a layer's output, one row per text.
# Each ..._back function returns one slope for every number that went in.
def table_back(G, X, W):                   # forward: X @ W.T + bias
    return G @ W, G.T @ X, G.sum(0)        # for X, for W, for the bias

def relu_back(G, S):                       # forward: S * (S > 0)
    return G * (S > 0)                     # at exactly 0 we use slope 0, as PyTorch does

def norm(X):                               # layer norm, the forward step
    C = X - X.mean(1, keepdims=True)
    spread = np.sqrt((C ** 2).mean(1, keepdims=True))
    return C / spread, spread

def norm_back(G, out, spread):
    along = (G * out).mean(1, keepdims=True)
    return (G - G.mean(1, keepdims=True) - out * along) / spread

def loss_back(Q, came):                    # where the walk starts: (Q - Y) / n
    G = Q.copy()
    G[np.arange(len(Q)), came] -= 1
    return G / len(Q)
# --- 2
def softmax(Z):
    e = np.exp(Z)
    return e / e.sum(1, keepdims=True)

# 5 texts, 4 inputs, 6 units, 3 words: four different sizes, so a wrong product crashes
rng = np.random.default_rng(0)
X, came = rng.normal(size=(5, 4)), np.array([2, 0, 1, 1, 2])
W1, bias = rng.normal(size=(6, 4)), rng.normal(size=6)
gain, W2 = rng.normal(size=6), rng.normal(size=(3, 6))

S = X @ W1.T + bias                        # forward: table and bias, layer norm, gain, relu, table
out, spread = norm(S)
U = out * gain
A = U * (U > 0)
Q = softmax(A @ W2.T)

G = loss_back(Q, came)                     # backward: the same layers, last one first
G, dW2, _ = table_back(G, A, W2)
G = relu_back(G, U)
dgain = (G * out).sum(0)                   # the gain is repeated for every text, so its slopes add
G = norm_back(G * gain, out, spread)       # G * gain: the slopes for what the gain multiplies
dX, dW1, dbias = table_back(G, X, W1)
# --- 3
import torch
import torch.nn.functional as F

t = [torch.tensor(v, requires_grad=True) for v in (X, W1, bias, gain, W2)]
x, w1, b, g, w2 = t
u = F.layer_norm(x @ w1.T + b, (6,), eps=0) * g
F.cross_entropy(torch.relu(u) @ w2.T, torch.tensor(came)).backward()
for name, ours, theirs in zip(('X', 'W1', 'bias', 'gain', 'W2'), (dX, dW1, dbias, dgain, dW2), t):
    print(f'{name:5}{str(ours.shape):8} largest difference {np.abs(ours - theirs.grad.numpy()).max():.0e}')
# --- 4
from grown import E, W1, W2, one_batch, pytorch_slopes   # the trained tables

heard, came = one_batch(128)               # 128 texts: four words each, and the word that came
X = E[heard].reshape(128, 128)             # look up the words: 4 x 32 = 128 numbers per text
S = X @ W1.T
A = S * (S > 0)
Q = softmax(A @ W2.T)

G, dW2, _ = table_back(loss_back(Q, came), A, W2)
G = relu_back(G, S)
dX, dW1, _ = table_back(G, X, W1)
dE = np.zeros_like(E)
np.add.at(dE, heard, dX.reshape(128, 4, 32))             # adds both slopes of a word heard twice

for name, ours, theirs in zip(('E', 'W1', 'W2'), (dE, dW1, dW2), pytorch_slopes(heard, came)):
    print(f'{name:3}{str(ours.shape):12} largest difference {np.abs(ours - theirs).max():.0e}')
# --- 5
def loss(W1):
    S = X @ W1.T
    return -np.log(softmax(S * (S > 0) @ W2.T)[np.arange(128), came]).mean()

up, down = W1.copy(), W1.copy()
up[116, 80] += 1e-5
down[116, 80] -= 1e-5
print('nudging  ', f'{(loss(up) - loss(down)) / 2e-5:9.6f}')
for name, table in (('G.T @ X  ', G.T @ X), ('G.T @ X.T', G.T @ X.T), ('G @ X    ', G @ X), ('X.T @ G  ', X.T @ G)):
    print(name, f'{table[116, 80]:9.6f}   loss after a step of 0.1: {loss(W1 - 0.1 * table):.6f}')
print('loss before the step:', f'{loss(W1):.6f}')
