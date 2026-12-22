"""Seed 0 of the course's grown model and of its rival: the loss of each on every held-out word, whether its likeliest word was right,
and the number of the story each word comes from."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, '../../src/world'))
import prepare as _p
DATA = os.path.expanduser('~/kb_data/math/world')
context, words, story = _p.load()['held']


def losses(name):
    return np.load(f'{DATA}/data/losses_{name}.npy').astype(float)


def hits(name):                                            # one forward pass over the held-out words: is the highest score the word that came?
    w, out = np.load(f'{DATA}/ckpt/{name}.npz'), []
    for i in range(0, len(words), 20000):
        c = context[i:i + 20000]
        out.append((np.maximum(w['E'][c].reshape(len(c), -1) @ w['W1'].T, 0) @ w['W2'].T).argmax(1) == words[i:i + 20000])
    return np.concatenate(out)


model, rival = losses('grown_seed0'), losses('rival_seed0')
model_right, rival_right = hits('grown_seed0'), hits('rival_seed0')
