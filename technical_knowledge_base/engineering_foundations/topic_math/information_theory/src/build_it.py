# --- 1
import numpy as np

def surprise(q):          return -np.log(q)                      # nats; divide by ln 2 for bits
def entropy(p):           return (p * surprise(p)).sum()
def cross_entropy(p, q):  return (p * surprise(q)).sum()         # p weighs, q is surprised
def kl(p, q):             return (p * np.log(p / q)).sum()       # needs every number of p and q above 0

p = np.array([0.25, 0.25, 0.5])                                  # the habit: cat, dog, sat
z = np.array([2., 1., 0.])                                       # the scores of lesson 0's model
q = np.exp(z) / np.exp(z).sum()
print(f"floor {entropy(p):.3f} + mistake {kl(p, q):.3f} = loss {cross_entropy(p, q):.3f} nats")
print(f"in bits: {entropy(p) / np.log(2):.3f} + {kl(p, q) / np.log(2):.3f} = {cross_entropy(p, q) / np.log(2):.3f}")
print(f"the other direction, KL(q, p): {kl(q, p):.3f}")
# --- 2
import torch
import torch.nn.functional as F

P, Z = torch.tensor(p)[None], torch.tensor(z)[None]              # one row each: a batch of one
logq = F.log_softmax(Z, dim=1)
print("cross_entropy(scores, p)          ", round(F.cross_entropy(Z, P).item(), 3))
print("kl_div(log q, p), batchmean       ", round(F.kl_div(logq, P, reduction="batchmean").item(), 3))
print("kl_div(log p, q), batchmean       ", round(F.kl_div(P.log(), logq.exp(), reduction="batchmean").item(), 3))
print("kl_div(log q, p), mean            ", round(F.kl_div(logq, P, reduction="mean").item(), 3))
# --- 3
from grown import batches

loss = own = n = 0
for scores, came in batches():                                   # (places, 2000) and the words that came
    logq = scores - scores.max(axis=1, keepdims=True)            # minus the largest: no overflow
    logq = logq - np.log(np.exp(logq).sum(axis=1, keepdims=True))
    loss += -logq[np.arange(len(came)), came].sum(dtype=float)   # the surprise of what came
    own += -(np.exp(logq) * logq).sum(dtype=float)               # the entropy of the prediction itself
    n += len(came)
print(f"{n} words: loss {loss / n:.3f}, perplexity {np.exp(loss / n):.1f}")
print(f"average entropy of its own predictions: {own / n:.3f}")
print(f"the same total per pair of words: loss {loss / (n / 2):.3f}, perplexity {np.exp(loss / (n / 2)):.1f}")
