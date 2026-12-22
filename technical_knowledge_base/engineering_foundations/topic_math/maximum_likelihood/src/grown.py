"""The grown model (seed 0 of the course's running world) on the held-out stories, cut into two halves by story: even story numbers to fit, odd ones to report."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
WORLD = os.path.join(HERE, '../../src/world'); sys.path.insert(0, WORLD)
import model as _m, prepare as _p
_z = np.load(os.path.join(os.path.expanduser('~/kb_data/math/world'), 'ckpt/grown_seed0.npz'))
_P = {k: _z[k].astype(np.float32) for k in ('E', 'W1', 'W2')}
contexts, came, story = _p.load()['held']
fit_half, report_half = np.flatnonzero(story % 2 == 0), np.flatnonzero(story % 2 == 1)


def batches(half, size=20000):
    """The scores and the words that came, 20,000 places at a time."""
    for i in range(0, len(half), size):
        k = half[i:i + size]
        h = _m.relu(_m.embed(_P['E'], contexts[k]) @ _P['W1'].T)
        yield h @ _P['W2'].T, came[k]
