"""The grown model (seed 0 of the course's running world), its vocabulary and its loss, for build_it.py and compute.py. Copied from lesson 8."""
import json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
_z = np.load(os.path.join(os.path.expanduser('~/kb_data/math/world'), 'ckpt/grown_seed0.npz'))
E, W1, W2 = (_z[k].astype(float) for k in ('E', 'W1', 'W2'))
words = json.load(open(os.path.join(HERE, '../../src/world/runs/vocab.json')))


def held_out(step=9):
    """Every ninth place in the stories the model was not trained on: the numbers of the last four words there, and of the word that came."""
    import sys
    sys.path.insert(0, os.path.join(HERE, '../../src/world')); sys.dont_write_bytecode = True
    import prepare
    heard, came, _ = prepare.load()['held']
    return heard[::step], came[::step]


def loss(scores, came):
    """The average of -ln(probability of the word that came)."""
    top = scores.max(1)
    total = np.log(np.exp(scores - top[:, None]).sum(1)) + top
    return (total - scores[np.arange(len(came)), came]).mean()
