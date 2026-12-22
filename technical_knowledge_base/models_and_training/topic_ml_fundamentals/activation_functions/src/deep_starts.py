"""Section 6: networks with two and eight hidden layers of 32 on the four simulated inboxes, with sigmoid, tanh and ReLU.
Eight starts on each inbox (32 runs a row), PyTorch's usual start, the inbox recipe of compute.py: held-out and training loss.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 ~/kb_data/mlf/venv/bin/python -B deep_starts.py      (four processes, under a minute; writes out/deep_starts.json)"""
import json, os, sys
from multiprocessing import Pool
os.environ['CUDA_VISIBLE_DEVICES'] = ''; os.environ['OMP_NUM_THREADS'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(HERE, '../../src/world'))
import numpy as np, torch
from sklearn.preprocessing import StandardScaler
from torch import nn
from exp_inbox import layers, prob, score, train
from inbox import make_inbox, split_by_customer
A = {'sigmoid': nn.Sigmoid, 'tanh': nn.Tanh, 'ReLU': nn.ReLU}; DEPTH = {'two': 2, 'eight': 8}


def inbox(s):
    torch.set_num_threads(1); b = make_inbox(seed=s); X, y = b['X'], b['urgent']; tr, te = split_by_customer(b, seed=s); Z = StandardScaler().fit(X[tr]).transform(X); L = {}
    for rep in range(8):
        for k in A:
            for name, deep in DEPTH.items():
                torch.manual_seed(s + 100 * rep); m = layers([6] + [32] * deep + [1], A[k]); train(m, Z[tr], y[tr], 20, lr=1e-2)
                L.setdefault(f'{k}, {name} layers', []).append([score(y[te], prob(m, Z[te]))[1], score(y[tr], prob(m, Z[tr]))[1]])
    return L


if __name__ == '__main__':
    with Pool(4) as p: R = p.map(inbox, range(4))
    out = {'trained': {}, 'torch': torch.__version__}
    for k in R[0]: v = np.array([r[k] for r in R]); out['trained'][k] = {'held-out loss': v[..., 0].mean(), 'training loss': v[..., 1].mean(), 'held-out loss by inbox': v[..., 0].mean(1).tolist(), 'standard error over starts': float(np.sqrt((v[..., 0].var(1, ddof=1) / 8).mean() / 4)), 'runs': v[..., 0].size}
    json.dump(out, open(os.path.join(HERE, 'out/deep_starts.json'), 'w'), indent=1); print(json.dumps(out, indent=1))
