"""The grown model (seed 0 of the course's world) and one held-out example, lesson 4's: after "girl learned an important" came "moral". 64-bit numbers.
Weights and text come from the course's world folder (prepare.py, then train.py). Used by build_it.py and compute.py."""
import json, os
import numpy as np
import torch
import torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__))
VOCAB = json.load(open(os.path.join(HERE, '../../src/world/runs/vocab.json')))
_z = np.load(os.path.expanduser('~/kb_data/math/world/ckpt/grown_seed0.npz'))
E, W1, W2 = (_z[k].astype(np.float64) for k in ('E', 'W1', 'W2'))      # word vectors, first table, second table
HEARD = [VOCAB.index(w) for w in 'girl learned an important'.split()]
CAME = VOCAB.index('moral')


def predict(heard=HEARD):
    h = np.maximum(W1 @ E[heard].reshape(-1), 0)
    z = W2 @ h
    return h, np.exp(z) / np.exp(z).sum()


def loss(heard=HEARD, came=CAME):
    return -np.log(predict(heard)[1][came])


def pytorch_slopes(heard, came):
    e, w1, w2 = (torch.tensor(a, requires_grad=True) for a in (E, W1, W2))
    F.cross_entropy(w2 @ torch.relu(w1 @ e[heard].reshape(-1)), torch.tensor(came)).backward()
    return e.grad.numpy(), w1.grad.numpy(), w2.grad.numpy()


def few_places():
    """Two weights of each table, the first two of lesson 4's twelve places."""
    return [(48, 23), (191, 30)], [(120, 48), (116, 80)], [(473, 26), (374, 28)]
