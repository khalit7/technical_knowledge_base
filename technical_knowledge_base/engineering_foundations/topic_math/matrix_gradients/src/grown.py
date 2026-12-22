"""The grown model (seed 0 of the course's world) and one batch of 128 held-out texts. 64-bit numbers.
Weights and text come from the course's world folder (prepare.py, then train.py). Used by build_it.py."""
import json, os
import numpy as np
import torch
import torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__))
VOCAB = json.load(open(os.path.join(HERE, '../../src/world/runs/vocab.json')))
_z = np.load(os.path.expanduser('~/kb_data/math/world/ckpt/grown_seed0.npz'))
E, W1, W2 = (_z[k].astype(np.float64) for k in ('E', 'W1', 'W2'))      # word vectors, first table, second table


def pytorch_slopes(heard, came):
    e, w1, w2 = (torch.tensor(a, requires_grad=True) for a in (E, W1, W2))
    F.cross_entropy(torch.relu(e[heard].reshape(len(heard), -1) @ w1.T) @ w2.T, torch.tensor(came)).backward()
    return e.grad.numpy(), w1.grad.numpy(), w2.grad.numpy()


def one_batch(n=128):
    """n held-out places, every 3,001st held-out word: the numbers of the four words before, and of the word that came."""
    import sys; sys.path.insert(0, os.path.join(HERE, '../../src/world')); import prepare
    C, Y, _ = prepare.load()['held']
    pick = np.arange(n) * 3001
    return C[pick].astype(int), Y[pick].astype(int)
