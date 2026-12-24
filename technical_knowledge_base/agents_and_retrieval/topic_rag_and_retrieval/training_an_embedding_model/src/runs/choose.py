"""Settings, on the 135 held-out claims only. Writes choose.json. GPU, about 6 minutes, under a lock.
  export OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1; CUDA_VISIBLE_DEVICES=1 nice -n 15 $P -B choose.py"""
import json, time, numpy as np, torch
from data import W, H, split
from loop import fit
torch.set_num_threads(4); s, clean, train, held, why = split(); marked = {q: list(s.rel[q]) for q in train}; ids = list(s.texts)
def score(m, qs):
    X, Q = W.encode(m, s.texts.values(), batch=256), W.encode(m, [s.claims[q] for q in qs]); r = {q: l for q, l in zip(qs, W.search(Q, X, ids, 100))}; return W.evaluate(r, s.rel, qs)
AT = (25, 50, 100, 200, 400); out = {'before': score(W.encoder('minilm', 'cuda'), held), 'grid': {}, 'temperature': {}}; print(out['before'], flush=True)
bm = W.BM25(s.texts); out['bm25'] = W.evaluate({q: bm.search(s.claims[q], 100) for q in held}, s.rel, held)
def runs(lr, steps, t, seeds=3):
    c = {a: [] for a in steps}
    for seed in range(seeds):
        m = W.encoder('minilm', 'cuda'); fit(m, s.claims, s.texts, marked, max(steps), lr=lr, seed=seed, t=t, at=steps, hook=lambda a: c[a].append(score(m, held)['ndcg@10'])); del m
    return c
t0 = time.time()
for lr in (1e-5, 2e-5, 5e-5, 1e-4):
    c = runs(lr, AT, .05); out['grid'][str(lr)] = c; print(lr, {a: round(np.mean(v), 4) for a, v in c.items()}, round(time.time() - t0), flush=True)
best = max(((np.mean(v), float(lr), a) for lr, c in out['grid'].items() for a, v in c.items())); out['chosen'] = {'lr': best[1], 'updates': best[2]}; print(out['chosen']); json.dump(out, open(f'{H}/choose.json', 'w'), indent=1)
for t in (.01, .02, .05, .1, .2, 1): out['temperature'][str(t)] = c = runs(best[1], (best[2],), t)[best[2]]; print('t', t, np.round(c, 4), flush=True)
json.dump(out, open(f'{H}/choose.json', 'w'), indent=1); print(round(time.time() - t0), 's')
