"""The grown model's table of word vectors: E (2,000 words, 32 learned numbers each), the words, and each word's place (its row)."""
import json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, '../../src/world')
DATA = os.path.expanduser('~/kb_data/math/world')


def load(name='grown_seed0', key='E'):
    return np.load(os.path.join(DATA, f'ckpt/{name}.npz'))[key].astype(float)


words = json.load(open(os.path.join(WORLD, 'runs/vocab.json')))
place = {w: i for i, w in enumerate(words)}
E = load()
