"""The grown model's scores for one held-out story. The model's forward pass comes from the running world and is used
here as a black box (lessons 3 and 5 open it): it hands back one row of 2,000 scores per word of the story."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, '../../src/world')
sys.dont_write_bytecode = True
sys.path.insert(0, WORLD)
import model, prepare                                       # noqa: E402

DATA = os.path.expanduser('~/kb_data/math/world')


def story_scores(number, name='grown_seed0'):
    """Z: (words, 2000) scores in float64; y: the place of the word that really came; words: those words as text."""
    C, Y, S = prepare.load()['held']
    w = np.load(os.path.join(DATA, f'ckpt/{name}.npz'))
    here = S == number
    Z, _ = model.forward(model.embed(w['E'].astype(float), C[here]), [w['W1'].astype(float), w['W2'].astype(float)])
    vocab = json.load(open(os.path.join(WORLD, 'runs/vocab.json')))
    return Z, Y[here], [vocab[i] for i in Y[here]]
