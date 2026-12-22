"""The grown model (seed 0 of the course's running world) on all its held-out words: scores, the words that came, and the vocabulary."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
WORLD = os.path.join(HERE, '../../src/world'); sys.path.insert(0, WORLD)
import model as _m, prepare as _p
_z = np.load(os.path.join(os.path.expanduser('~/kb_data/math/world'), 'ckpt/grown_seed0.npz'))
_P = {k: _z[k].astype(np.float32) for k in ('E', 'W1', 'W2')}
contexts, came, story = _p.load()['held']
vocab = json.load(open(os.path.join(WORLD, 'runs/vocab.json')))


def scores(c):
    return _m.relu(_m.embed(_P['E'], c) @ _P['W1'].T) @ _P['W2'].T


def batches(size=20000):
    """The scores and the words that came, 20,000 places at a time."""
    for i in range(0, len(came), size):
        yield scores(contexts[i:i + size]), came[i:i + size]
