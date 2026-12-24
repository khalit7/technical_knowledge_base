"""Settings for training on NFCorpus, on its 324 development questions only. Writes choose_food.json. GPU, about 4 minutes, under a lock."""
import json, numpy as np, torch
from arms import W, H, nf, nids, FOOD, start
from loop import fit
def dev(m): X, Q = W.encode(m, nf.texts.values(), batch=256), W.encode(m, [nf.claims[q] for q in nf.dev]); return W.evaluate({q: l for q, l in zip(nf.dev, W.search(Q, X, nids, 100))}, nf.rel, nf.dev)['ndcg@10']
o = {'training questions kept': len(FOOD), 'left out': len(nf.train) - len(FOOD), 'pairs': sum(map(len, FOOD.values())), 'before': dev(start()), 'dev nDCG@10': {}}; print(o, flush=True)
def go(lr, at):
    m = start(); fit(m, nf.claims, nf.texts, FOOD, max(at), lr=lr, at=at, hook=lambda a: (o['dev nDCG@10'].__setitem__(f'{lr} {a}', dev(m)), print(lr, a, o['dev nDCG@10'][f'{lr} {a}'], flush=True)))
go(2e-5, (100, 400, 1600)); a = int(max(o['dev nDCG@10'], key=o['dev nDCG@10'].get).split()[1]); go(5e-5, (a,)); b = max(o['dev nDCG@10'], key=o['dev nDCG@10'].get).split(); o['chosen'] = {'lr': float(b[0]), 'updates': int(b[1])}; print(o['chosen']); json.dump(o, open(f'{H}/choose_food.json', 'w'), indent=1)
