"""The grown model (seed 0 of the course's running world), its vocabulary, places in its stories and its loss, for build_it.py and compute.py. Copied from lesson 7 (word_pairs added)."""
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


def places(part, n, seed=0):
    """n random places in the stories ('train' or 'held'): the numbers of the last four words there, and of the word that came."""
    import sys
    sys.path.insert(0, os.path.join(HERE, '../../src/world')); sys.dont_write_bytecode = True
    import prepare
    heard, came, _ = prepare.load()[part]
    pick = np.random.default_rng(seed).permutation(len(came))[:n]
    return heard[pick], came[pick]


def loss(scores, came):
    """The average of -ln(probability of the word that came)."""
    top = scores.max(1)
    total = np.log(np.exp(scores - top[:, None]).sum(1)) + top
    return (total - scores[np.arange(len(came)), came]).mean()


def word_pairs():
    """Every place in the training stories: the last word before it and the word that came (row numbers)."""
    import sys
    sys.path.insert(0, os.path.join(HERE, '../../src/world')); sys.dont_write_bytecode = True
    import prepare
    heard, came, _ = prepare.load()['train']
    return heard[:, 3], came
