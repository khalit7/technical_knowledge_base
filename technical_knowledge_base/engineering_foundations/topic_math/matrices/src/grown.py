"""The grown model's three learned matrices (seed 0 of the course's running world) and its vocabulary, for build_it.py."""
import json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
_z = np.load(os.path.join(os.path.expanduser('~/kb_data/math/world'), 'ckpt/grown_seed0.npz'))
E, W1, W2 = (_z[k].astype(float) for k in ('E', 'W1', 'W2'))
words = json.load(open(os.path.join(HERE, '../../src/world/runs/vocab.json')))


def last_four(phrases):
    """One row per phrase: the numbers of its last four words, with 0 (the mark <end>) where the phrase is shorter."""
    rows = [([0] * 4 + [words.index(w) for w in p.split()])[-4:] for p in phrases]
    return np.array(rows)
