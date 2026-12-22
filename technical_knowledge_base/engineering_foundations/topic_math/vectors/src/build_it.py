# The code printed on the page. Its real output is out/build_it.txt; check_numbers.py compares both with the page.
# --- 1
import numpy as np

def cosine(u, v):
    return (u @ v) / (np.linalg.norm(u) * np.linalg.norm(v))

x = np.array([2., 1.])                 # heard "cat dog cat"
rows = {'cat': [1., 0.], 'dog': [0., 1.], 'sat': [1., -2.]}
for word, row in rows.items():
    w = np.array(row)
    print(word, x @ w, cosine(x, w).round(3))
# --- 2
from word_table import E, words, place  # the grown model's table

cat, dog, sat = E[place['cat']], E[place['dog']], E[place['sat']]
print(E.shape, cosine(cat, dog).round(3), cosine(cat, sat).round(3))

def nearest(word, k=5):
    v = E[place[word]]
    dots = E @ v                       # one dot product per row
    cos = dots / (np.linalg.norm(E, axis=1) * np.linalg.norm(v))
    best = np.argsort(-cos)[1:k + 1]   # highest first, not itself
    return [words[i] for i in best]

for word in ['cat', 'sat', 'red', 'park']:
    print(word, nearest(word))
# --- 3
import torch
import torch.nn.functional as F

theirs = F.cosine_similarity(torch.tensor(E), torch.tensor(cat), dim=1)
ours = np.array([cosine(row, cat) for row in E])
print(np.abs(ours - theirs.numpy()).max() < 1e-12)
top = theirs.topk(6).indices[1:]       # skip cat itself
print([words[i] for i in top] == nearest('cat'))
# --- 4
rng = np.random.default_rng(0)
for d in [3, 32, 768]:
    u, v = rng.standard_normal((2, 20_000, d))
    cos = (u * v).sum(1) / np.linalg.norm(u, axis=1) / np.linalg.norm(v, axis=1)
    print(d, (np.abs(cos) > 0.3).mean().round(3), np.abs(cos).max().round(3))
