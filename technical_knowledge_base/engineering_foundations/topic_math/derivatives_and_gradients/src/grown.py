"""The grown model (seed 0) on one held-out example: after "girl learned an important" came "moral". 64-bit numbers.
Weights and text come from the course's world folder (prepare.py, then train.py). Used by build_it.py, which writes the prediction and the loss itself."""
import json, os, sys
import numpy as np
import torch
import torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, '../../src/world')
VOCAB = json.load(open(os.path.join(WORLD, 'runs/vocab.json')))
_z = np.load(os.path.expanduser('~/kb_data/math/world/ckpt/grown_seed0.npz'))
E, W1, W2 = (_z[k].astype(np.float64) for k in ('E', 'W1', 'W2'))      # word vectors, first table, last table
HEARD = [VOCAB.index(w) for w in 'girl learned an important'.split()]
CAME = VOCAB.index('moral')


def predict():
    """The input of the last table (h) and the probabilities (q), from the weights as they are now."""
    x = E[HEARD].reshape(-1)                               # the four words' vectors, side by side
    h = np.maximum(W1 @ x, 0)                              # first table, then relu
    z = W2 @ h
    return h, np.exp(z) / np.exp(z).sum()


def loss():
    return -np.log(predict()[1][CAME])


def pytorch_slopes():
    e, w1, w2 = (torch.tensor(a, requires_grad=True) for a in (E, W1, W2))
    F.cross_entropy(w2 @ torch.relu(w1 @ e[HEARD].reshape(-1)), torch.tensor(CAME)).backward()
    return e.grad.numpy(), w1.grad.numpy(), w2.grad.numpy()


def twelve_places():
    """Four weights from each table, among those this example uses: rows of the words heard, units that are on, the three likeliest words and the true one."""
    r = np.random.default_rng(4)
    on = np.flatnonzero(predict()[0]); top = np.argsort(-predict()[1])[:3]
    words = [top[0], top[1], top[2], CAME]
    return ([(int(i), int(j)) for i, j in zip(HEARD, r.integers(0, 32, 4))],
            [(int(i), int(j)) for i, j in zip(r.choice(on, 4, replace=False), r.integers(0, 128, 4))],
            [(int(i), int(j)) for i, j in zip(words, r.choice(on, 4, replace=False))])
