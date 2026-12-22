"""The grown model (seed 0 of the course's running world) in PyTorch, and places in its training stories, for build_it.py and compute.py."""
import os, sys
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
_z = np.load(os.path.join(os.path.expanduser('~/kb_data/math/world'), 'ckpt/grown_seed0.npz'))


def tables(when=''):
    """E, W1 and W2 after training, or before it with when='_start'."""
    return [torch.tensor(_z[k + when], dtype=torch.float64, requires_grad=True) for k in ('E', 'W1', 'W2')]


def places(n, seed=0):
    """n random places in the training stories: the numbers of the last four words there, and of the word that came."""
    sys.path.insert(0, os.path.join(HERE, '../../src/world')); sys.dont_write_bytecode = True
    import prepare
    heard, came, _ = prepare.load()['train']
    pick = np.random.default_rng(seed).permutation(len(came))[:n]
    return torch.tensor(heard[pick]).long(), torch.tensor(came[pick]).long()


def loss_on(n, seed=0):
    """The model's mean loss on n places, as a function of its three tables."""
    heard, came = places(n, seed)

    def loss(weights):
        E, W1, W2 = weights
        hidden = torch.relu(E[heard].reshape(len(heard), -1) @ W1.T)
        return torch.nn.functional.cross_entropy(hidden @ W2.T, came)
    return loss
