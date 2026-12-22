"""The course's children's stories as pairs (the word before, the next word), as word numbers below 2,000."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, '../../src/world'))
import prepare as _p
_d = _p.load()


def pairs(which):                                          # 'held': 447,290 pairs kept back for testing; 'train': 4,006,918
    contexts, words = _d[which][0], _d[which][1]
    return np.asarray(contexts)[:, -1].astype(np.int64), np.asarray(words).astype(np.int64)
