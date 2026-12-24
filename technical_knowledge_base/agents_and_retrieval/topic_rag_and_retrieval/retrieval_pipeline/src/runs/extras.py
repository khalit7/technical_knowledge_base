"""The tiny library by hand, two real claims followed through both ways of merging, k = 1 against 60, the raw sum, and NFCorpus (PLAN.md, question 7). CPU, about two minutes. Writes extras.json.
  OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B extras.py
Not in the plan, added while writing: the raw sum (the tempting wrong idea of section 2) and the range of k = 1 against k = 60. Both are called that on the page."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [H, f'{T}/src/world', f'{T}/src/lesson0']
import numpy as np, ragw as W, fuse, measure as L
s, R, r4 = L.s, L.R, L.r4; out = {}; tiny = json.load(open(f'{W.HERE}/out/tiny.json'))['claims']
for c, v in tiny.items():
    b, m = dict(map(tuple, v['ranking']['bm25'])), dict(map(tuple, v['ranking']['minilm'])); g = fuse.rrf([list(b), list(m)]); assert [[n, round(x, 6)] for n, x in g] == v['ranking']['rrf']
    out.setdefault('tiny', {})[c] = {'bm25': b, 'minilm': m, 'rrf': {n: round(x, 5) for n, x in g}, 'stretched words': {n: r4(x) for n, x in fuse.stretch(b).items()}, 'stretched meaning': {n: r4(x) for n, x in fuse.stretch(m).items()}, 'weighted 0.5': {n: r4(x) for n, x in fuse.weighted(b, m, .5)}, 'raw sum': {n: r4(b.get(n, 0) + m[n]) for n in sorted(m, key=lambda n: -b.get(n, 0) - m[n])}}
def find(t): return next(q for q in s.test if s.claims[q].startswith(t))
def place(l, d): return l.index(d) + 1 if d in l else None
for name, t in (('CTCF', 'Recurrent mutations occur frequently within CTCF'), ('Bcl2', 'Silencing of Bcl2 is important')):
    q = find(t); b, m = R['bm25'][q], R['minilm'][q]; B, C = L.ids(b), L.ids(m); d = min(s.rel[q], key=lambda x: min(place(B, x) or 9999, place(C, x) or 9999)); f = L.rrf('bm25', 'minilm', q); n, x, y = L.pair('bm25', 'minilm', q); j = n.index(d); g = L.mix((n, x, y), .5)
    row = lambda z: {'title': s.docs[z]['title'], 'marked': z in s.rel[q], 'bm25': place(B, z), 'minilm': place(C, z), 'rrf': round(sum(1 / (60 + p) for p in (place(B, z), place(C, z)) if p), 5), 'words': r4(x[n.index(z)]), 'meaning': r4(y[n.index(z)]), 'mixed': r4((x[n.index(z)] + y[n.index(z)]) / 2)}
    out[name] = {'claim id': q, 'claim': s.claims[q], 'label': s.label(q), 'marked abstract': d, **row(d), 'bm25 score': b[place(B, d) - 1][1], 'cosine': m[place(C, d) - 1][1], 'bm25 high, low': [b[0][1], b[-1][1], len(b)], 'cosine high, low': [m[0][1], m[-1][1], len(m)], 'place by rrf': place(f, d), 'place by weight 0.5': place(g, d), 'place by rrf, k': {k: place(L.rrf('bm25', 'minilm', q, k), d) for k in (0, 1, 5, 10, 20, 60, 100, 1000)}, 'place by weight': {str(w): place(L.mix((n, x, y), w), d) for w in L.GRID}, 'first eight by rrf': [row(z) for z in f[:8]], 'first six by weight 0.5': [row(z) for z in g[:6]], 'first three by bm25': [row(z) for z in B[:3]], 'first three by minilm': [row(z) for z in C[:3]]}
raw = {q: sorted({**dict(R['bm25'][q]), **dict(R['minilm'][q])}, key=lambda d, a=dict(R['bm25'][q]), b=dict(R['minilm'][q]): -a.get(d, 0) - b.get(d, 0))[:100] for q in s.test}; L.M['raw'] = {q: L.one(raw[q], q) for q in s.test}
top = lambda n: [r4(np.percentile([R[n][q][0][1] for q in s.answerable], p)) for p in (5, 50, 95)]
out['raw sum'] = {'top score, 5th 50th 95th percentile, the 188': {n: top(n) for n in ('bm25', 'minilm')}, 'nDCG@10, 188': r4(np.mean([L.M['raw'][q]['ndcg@10'] for q in s.answerable])), 'first three, 188': int(sum(L.M['raw'][q]['hit@3'] for q in s.answerable)), 'the same first three as bm25, of 188': sum(set(raw[q][:3]) == set(L.ids(R['bm25'][q])[:3]) for q in s.answerable)}
L.M['rrf1'] = {q: L.one(L.rrf('bm25', 'minilm', q, 1), q) for q in L.ALL}; out['k = 1 minus k = 60, minilm'] = {k: {m: L.minus('rrf1', 'rrf-minilm', k, m) for m in ('hit@3', 'ndcg@10')} for k in ('188', '300', '320')}

# ---- NFCorpus
import torch; torch.set_num_threads(4)
nf = W.nfcorpus(); bm = W.BM25(nf.texts); N = {'bm25': {**W.run('nfcorpus', 'bm25'), **{q: bm.search(nf.claims[q], 1000) for q in nf.dev}}}; one = lambda l, q: W.one(l, nf.rel[q]); o = out['nfcorpus'] = {'test questions': len(nf.test), 'development questions': len(nf.dev), 'questions in both': len(set(nf.test) & set(nf.dev)), 'means': {}, 'paired, plain': {}}
for n in ('minilm', 'bge', 'qwen3'):
    N[n] = dict(W.run('nfcorpus', n))
    if n != 'qwen3': d, X = W.vectors('nfcorpus', n, 'docs'); Q = W.encode(W.encoder(n), [nf.claims[q] for q in nf.dev], W.prefix(n, 'nfcorpus')); N[n].update(zip(nf.dev, W.search(Q, X, d, 1000)))
S = {n: {q: one(L.ids(N[n][q]), q) for q in nf.test} for n in N}
def pair(n, q): A, B = N['bm25'][q], N[n][q]; i = {}; [i.setdefault(d, len(i)) for d in L.ids(A) + L.ids(B)]; x, y = np.zeros(len(i)), np.zeros(len(i)); A and x.__setitem__([i[d] for d in L.ids(A)], L.stretched(A)); y[[i[d] for d in L.ids(B)]] = L.stretched(B); return list(i), x, y
for n in ('minilm', 'bge', 'qwen3'):
    S['rrf-' + n] = {q: one([d for d, _ in W.rrf([L.ids(N['bm25'][q]), L.ids(N[n][q])])], q) for q in nf.test}
    if n != 'qwen3':
        t = np.array([[one(L.mix(p, w), q)['ndcg@10'] for w in L.GRID] for q in nf.dev for p in [pair(n, q)]]).mean(0); w = float(L.GRID[int(L.choose(t)[0])]); o[f'w chosen on development, {n}'] = w; S['w-' + n] = {q: one(L.mix(pair(n, q), w), q) for q in nf.test}
o['means'] = {n: {m: r4(np.mean([v[m] for v in S[n].values()])) for m in ('ndcg@10', 'recall@100')} for n in S}
for b, a in [(x, y) for n in ('minilm', 'bge', 'qwen3') for x, y in (('rrf-' + n, 'bm25'), ('rrf-' + n, n), ('w-' + n, 'rrf-' + n), ('w-' + n, n)) if x in S]: o['paired, plain'][f'{b} minus {a}'] = {m: W.paired([S[a][q][m] for q in nf.test], [S[b][q][m] for q in nf.test]) for m in ('ndcg@10', 'recall@100')}
json.dump(out, open(f'{H}/extras.json', 'w'), indent=1, ensure_ascii=False); print('wrote extras.json')
