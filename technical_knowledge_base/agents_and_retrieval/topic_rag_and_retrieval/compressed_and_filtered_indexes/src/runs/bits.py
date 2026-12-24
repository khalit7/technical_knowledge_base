"""One bit a number, on three models: wren's library (5,183 abstracts, the 300 claims) with MiniLM, bge-small, Qwen3-Embedding-0.6B (all 1,024 numbers, and its first 512, 384 and 256, brought back to length 1).
For each: how lopsided the signs are, ANN recall@10 of the bits alone and after rescoring 100, the same after the mean vector of the library is taken off first (documents and claims), and with a random rotation; nDCG@10. int8 too. Paired intervals: claims drawn again; claims that share a marked abstract drawn together.
Writes out/bits.json.   usage: python -B bits.py"""
import json, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../../src/world'); import ragw as W
s = W.scifact(); out = {}
par = {c: c for c in s.test}
def root(c):
    while par[c] != c: c = par[c]
    return c
by = {}
for c in s.test:
    for d in s.rel[c]: by.setdefault(d, []).append(c)
for g in by.values():
    for c in g[1:]: par[root(c)] = root(g[0])
G = {}
for i, c in enumerate(s.test): G.setdefault(root(c), []).append(i)
G = [np.array(g) for g in G.values()]; rng = np.random.default_rng(0); DR = [np.concatenate([G[j] for j in rng.integers(0, len(G), len(G))]) for _ in range(10000)]
def rng95(d): p = np.percentile([d[i].mean() for i in DR], [2.5, 97.5]); return [round(float(x), 4) for x in p]
def nd(I, ids): return np.array([W.one([ids[j] for j in I[i]], s.rel[c])['ndcg@10'] for i, c in enumerate(s.test)])
def test(name, X, Q, ids):
    S = Q @ X.T; T = np.argsort(-S, 1, kind='stable')[:, :10]; base = nd(T, ids); r = dict(numbers=X.shape[1], bytes_float=X.shape[1] * 4, bytes_bits=X.shape[1] // 8, ndcg=round(float(base.mean()), 4), marked_side=None)
    p = (X > 0).mean(0); p = np.maximum(p, 1 - p); r['numbers where 9 of 10 abstracts have the same sign'] = round(float((p > .9).mean()), 4); r['length of the mean vector'] = round(float(np.linalg.norm(X.mean(0))), 4); r['bits that differ, two random abstracts, share'] = round(float(np.mean((X[:2500] > 0) != (X[2500:5000] > 0))), 4)
    def go(k, A, B):
        a, b = np.where(A > 0, 1., -1.), np.where(B > 0, 1., -1.); I = np.argsort(-(b @ a.T), 1, kind='stable')[:, :100]; R = np.stack([I[i][np.argsort(-S[i, I[i]], kind='stable')[:10]] for i in range(len(Q))]); rc = lambda Z: np.array([len(set(x[:10]) & set(t)) / 10 for x, t in zip(Z, T)])
        v = dict(alone=round(float(rc(I).mean()), 4), rescored100=round(float(rc(R).mean()), 4)); n1, n2 = nd(I[:, :10], ids), nd(R, ids); v.update(ndcg_alone=round(float(n1.mean()), 4), ndcg_alone_diff=round(float((n1 - base).mean()), 4), ndcg_alone_95=rng95(n1 - base), ndcg_rescored=round(float(n2.mean()), 4), ndcg_rescored_diff=round(float((n2 - base).mean()), 4), ndcg_rescored_95=rng95(n2 - base)); r[k] = v; return rc(I)
    a = go('bits', X, Q); m = X.mean(0); b = go('bits, mean taken off', X - m, Q - m); r['mean off minus plain, recall'] = [round(float((b - a).mean()), 4)] + rng95(b - a)
    O = np.linalg.qr(np.random.default_rng(1).normal(size=(X.shape[1],) * 2))[0].astype(np.float32); go('bits, rotated at random', X @ O, Q @ O); go('bits, mean off and rotated', (X - m) @ O, (Q - m) @ O)
    lo, hi = X.min(0), X.max(0); C = np.round((X - lo) / (hi - lo) * 255); Y = lo + C * (hi - lo) / 255; I = np.argsort(-(Q @ Y.T), 1, kind='stable')[:, :10]; n = nd(I, ids); r['int8'] = dict(alone=round(float(np.mean([len(set(x) & set(t)) / 10 for x, t in zip(I, T)])), 4), ndcg=round(float(n.mean()), 4), diff=round(float((n - base).mean()), 4), diff_95=rng95(n - base)); out[name] = r; print(name, json.dumps(r, indent=0).replace('\n', ' '), flush=True)
for m in ('minilm', 'bge', 'qwen3'):
    ids, X = W.vectors('scifact', m, 'docs'); q, Q = W.vectors('scifact', m, 'claims'); pos = {c: i for i, c in enumerate(q)}; Q = Q[[pos[c] for c in s.test]]; test(m, X, Q, ids)
    if m == 'qwen3':
        for d in (512, 384, 256): cut = lambda A: A[:, :d] / np.linalg.norm(A[:, :d], axis=1, keepdims=True); test(f'qwen3 first {d}', cut(X), cut(Q), ids)
json.dump(out, open(HERE + '/out/bits.json', 'w'), indent=1)
