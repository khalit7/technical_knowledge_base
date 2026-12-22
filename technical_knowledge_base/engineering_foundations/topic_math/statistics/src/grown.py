"""The grown model (seed 0 of the course's running world): its loss on every held-out word, and the number of the story each word comes from."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
WORLD = os.path.join(HERE, '../../src/world'); sys.path.insert(0, WORLD)
import prepare as _p
_c, words, story = _p.load()['held']
loss = np.load(os.path.join(os.path.expanduser('~/kb_data/math/world'), 'data/losses_grown_seed0.npy')).astype(float)
