"""The grown model (seed 0 of the course's world) and its held-out text, for build_it.py and compute.py. Weights and text: ../../src/world (prepare.py, then train.py)."""
import json, os, sys
import numpy as np
import torch
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/world')
sys.path.insert(0, W); sys.dont_write_bytecode = True
import prepare
VOCAB = json.load(open(os.path.join(W, 'runs/vocab.json')))
_z = np.load(os.path.expanduser('~/kb_data/math/world/ckpt/grown_seed0.npz'))
TABLES = [torch.tensor(_z[k]) for k in ('E', 'W1', 'W2')]            # word vectors, first table, second table, 32 bits
_c, _y = prepare.load()['held'][:2]
heard, came = torch.tensor(np.asarray(_c)).long(), torch.tensor(np.asarray(_y)).long()      # 447,290 held-out words, each with the four words before it


def scores(dtype, rows=slice(None)):
    """The 2,000 scores for each text, with the weights and every step in dtype."""
    E, W1, W2 = (t.to(dtype) for t in TABLES)
    return torch.relu(E[heard[rows]].reshape(-1, 128) @ W1.T) @ W2.T


def batches(size=4096):
    return [slice(i, i + size) for i in range(0, len(heard), size)]


def text(words):
    global heard
    return torch.tensor([[VOCAB.index(w) for w in words.split()]])
