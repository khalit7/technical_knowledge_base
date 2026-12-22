# The code printed in the section "Build it". Its real output is out/blocks.json; check_numbers.py compares both with the page.
# --- 1
import numpy as np

def matmul(A, B):
    rows, inner = A.shape
    assert inner == B.shape[0], f"inner sizes differ: {A.shape} times {B.shape}"
    cols = B.shape[1]
    out = np.zeros((rows, cols))
    for i in range(rows):                    # a row of A
        for j in range(cols):                # a column of B
            for k in range(inner):           # the size that vanishes
                out[i, j] += A[i, k] * B[k, j]
    return out

W = np.array([[1., 0.], [0., 1.], [1., -2.]])          # rows cat, dog, sat
X = np.array([[2., 1.], [0., 1.]])                     # "cat dog cat" and "dog"
print(matmul(X, W.T))
try:
    matmul(X, W)
except AssertionError as e:
    print(e)
# --- 2
from grown import E, W1, W2, words, last_four

phrases = ["the little dog", "once upon a", "lily was very"]
inputs = E[last_four(phrases)].reshape(3, 128)         # lay each phrase's 4 rows of 32 end to end
hidden = np.maximum(matmul(inputs, W1.T), 0)           # first matrix, then relu
Z = matmul(hidden, W2.T)                               # second matrix: 2,000 scores per phrase
print(inputs.shape, hidden.shape, Z.shape)

q = np.exp(Z) / np.exp(Z).sum(axis=-1, keepdims=True)
for text, row in zip(phrases, q):
    print(text, "->", words[row.argmax()], row.max().round(3))
# --- 3
import torch
from torch import nn

first, second = nn.Linear(128, 128, bias=False), nn.Linear(128, 2000, bias=False)
net = nn.Sequential(first, nn.ReLU(), second).double()
with torch.no_grad():
    first.weight.copy_(torch.tensor(W1))
    second.weight.copy_(torch.tensor(W2))              # fits as it is: nn.Linear stores (out, in)
    theirs = net(torch.tensor(inputs)).numpy()
print(tuple(second.weight.shape), abs(Z - theirs).max() < 1e-9)
# --- 4
P = np.array([[1/4, 1/4, 1/2], [1/2, 1/4, 1/4]])       # how often each word came, by phrase
best = np.linalg.solve(X, np.log(P)).T                 # one column of wanted scores per word
print(best.round(3))

which = np.array([0, 0, 0, 0, 1, 1, 1, 1])             # the eight examples: four after each phrase
came  = np.array([0, 1, 2, 2, 0, 0, 1, 2])             # the word that came (0 cat, 1 dog, 2 sat)
for weights in (W, best):
    Z = X @ weights.T
    q = np.exp(Z) / np.exp(Z).sum(axis=-1, keepdims=True)
    right = q[which, came]                             # row of the phrase, column of the word that came
    print(-np.log(right).mean().round(3))
