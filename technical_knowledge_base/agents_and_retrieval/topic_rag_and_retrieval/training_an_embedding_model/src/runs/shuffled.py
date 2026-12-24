"""Run C of PLAN_2.md: the first-stage network trained on right pairs dealt out wrongly, and its score without its mean vector. Writes shuffled.json."""
import json, random, sys, numpy as np, torch
sys.dont_write_bytecode = True
from arms import W, H, C, s, ids, tr, start
from loop import fit
n = lambda v: v / np.linalg.norm(v, axis=1, keepdims=True)
def ev(X, Q): r = {q: l for q, l in zip(s.test, W.search(Q, X, ids, 100))}; e = {q: W.one([d for d, _ in r[q]], s.rel[q]) for q in s.test}; return {'ndcg@10': {q: e[q]['ndcg@10'] for q in e}, 'mean': round(float(np.mean([e[q]['ndcg@10'] for q in e])), 4), 'first three of the 188': int(sum(e[q]['hit@3'] for q in s.answerable))}
def vec(m): return W.encode(m, s.texts.values(), batch=256), W.encode(m, [s.claims[q] for q in s.test])
if __name__ == '__main__':
    X, Q = vec(start('unpaired')); out = {'as it is': ev(X, Q), 'mean vectors subtracted': ev(n(X - X.mean(0)), n(Q - Q.mean(0))), 'mean cosine of two abstracts': round(float((X[:1000] @ X[1000:2000].T).mean()), 3), 'shuffled': []}
    for seed in range(5):
        v = list(tr.values()); random.Random(5 + seed).shuffle(v); m = start('unpaired'); fit(m, s.claims, s.texts, dict(zip(tr, v)), C['updates'], lr=C['lr'], seed=seed, batch=32); out['shuffled'].append(ev(*vec(m))); json.dump(out, open(f'{H}/shuffled.json', 'w')); del m; print('shuffled', seed, 'done', flush=True)
