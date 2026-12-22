"""The grown model (seed 0 of the course's running world): the scores of its 2,000 words after a few words of text."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
WORLD = os.path.join(HERE, '../../src/world'); sys.path.insert(0, WORLD)
import json, model as _m
_z = np.load(os.path.join(os.path.expanduser('~/kb_data/math/world'), 'ckpt/grown_seed0.npz'))
words = json.load(open(os.path.join(WORLD, 'runs/vocab.json')))


def scores_after(text):
    """The model reads the last four words; before a text starts there is only <end> (word 0)."""
    c = ([0] * 4 + [words.index(w) for w in text.split()])[-4:]
    h = _m.relu(_m.embed(_z['E'], np.array([c])) @ _z['W1'].T)
    return (h @ _z['W2'].T)[0].astype(float)
