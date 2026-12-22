"""The grown model (seed 0 of the course's running world) on every held-out word: the probability of its favourite, and whether the favourite came."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
WORLD = os.path.join(HERE, '../../src/world'); sys.path.insert(0, WORLD)
import model as _m, prepare as _p
_z = np.load(os.path.join(os.path.expanduser('~/kb_data/math/world'), 'ckpt/grown_seed0.npz'))
P = {k: _z[k].astype(float) for k in ('E', 'W1', 'W2')}; start = _z['E_start'].astype(float)
contexts, came, _ = _p.load()['held']


def scores(c): return _m.forward(_m.embed(P['E'], c), [P['W1'], P['W2']])[0]


favourite, came_true = np.empty(len(came)), np.empty(len(came), bool)
for i in range(0, len(came), 20000):
    q = _m.softmax(scores(contexts[i:i + 20000])); favourite[i:i + 20000] = q.max(1); came_true[i:i + 20000] = q.argmax(1) == came[i:i + 20000]
