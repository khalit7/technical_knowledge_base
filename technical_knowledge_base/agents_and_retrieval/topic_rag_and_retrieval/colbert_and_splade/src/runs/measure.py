"""Every number of PLAN.md except the times. CPU, about ten minutes; needs enc.py's and card.py's files and the world's runs.
  OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B measure.py      writes out.json (and the runs, $RAGW/../l9/runs.json)"""
import json, os, sys, numpy as np, scipy.sparse as sp, enc, ragw as W
s, f = W.scifact(), W.nfcorpus(); NEW = enc.TC.sets()[2]; ALL = s.test + NEW; L9 = os.path.expanduser('~/kb_data/rag/l9'); r4 = lambda x: round(float(x), 4); SETS = {'188': s.answerable, '300': s.test, '320': NEW, 'food': f.test}
D = {'scifact': s, 'nfcorpus': f}; QS = {'scifact': ALL, 'nfcorpus': f.test}; IDS = {k: list(D[k].texts) for k in D}
def tokens(st, m, w): z = np.load(f'{enc.OUT}/{st}_{m}_{w}.npz'); assert json.load(open(f'{enc.OUT}/{st}_{w}_ids.json')) == (QS[st] if w == 'claims' else IDS[st]); return z['vectors'].astype(np.float32), z['start'], z['tokens']
def sparse(st, m, w): return sp.load_npz(f'{enc.OUT}/{st}_{m}_{w}.npz').astype(np.float32)
def maxsims(Q, V, start):
    """MaxSim of one claim (rows of Q) with every text: the best row of each text for each claim row. Returns claim rows x texts."""
    return np.maximum.reduceat(Q @ V.T, start[:-1], axis=1)
def order(x, ids, k=1000): j = np.argsort(-x, kind='stable')[:k]; return [(ids[i], float(x[i])) for i in j]
def late(st, m, V=None, keep=None):
    """Every claim against the whole library: {claim: [(id, MaxSim)]}; keep(claim index, tokens) says which claim rows count."""
    v, a, _ = tokens(st, m, 'docs'); v = v if V is None else V; q, b, t = tokens(st, m, 'claims'); out = {}
    for i, c in enumerate(QS[st]):
        X = maxsims(q[b[i]:b[i + 1]], v, a); out[c] = order(X.sum(0) if keep is None else X[keep(t[b[i]:b[i + 1]])].sum(0), IDS[st])
    return out
def dot(st, m): d = sparse(st, m, 'docs').T.tocsr(); q = sparse(st, m, 'claims'); X = (q @ d).toarray(); return {c: order(X[i], IDS[st]) for i, c in enumerate(QS[st])}
def after(first, score, k=100):
    """The first k of one list in the order of another score; the rest stay behind them."""
    out = {}
    for q, l in first.items(): h = [d for d, _ in l[:k]]; out[q] = sorted(((d, score[q][d]) for d in h), key=lambda x: -x[1]) + [(d, -1e9) for d, _ in l[k:]]
    return out
R = {}; bm = W.BM25(s.texts); one = lambda l, q, st: W.one([d for d, _ in l], D[st].rel[q])
R['bm25'] = {'scifact': {**W.run('scifact', 'bm25'), **{q: bm.search(s.claims[q], 1000) for q in NEW}}, 'nfcorpus': W.run('nfcorpus', 'bm25')}
for n in W.EMBEDDERS:
    d, X = W.vectors('scifact', n, 'docs'); qi, Q = W.vectors('scifact', n, 'claims'); at = {q: i for i, q in enumerate(qi)}; R[n] = {'scifact': {**W.run('scifact', n), **dict(zip(NEW, W.search(Q[[at[q] for q in NEW]], X, d, 1000)))}, 'nfcorpus': W.run('nfcorpus', n)}
MASK = 103
for m in ('small', 'v2'):
    full = {}
    for st in D:
        v, a, _ = tokens(st, m, 'docs'); q, b, t = tokens(st, m, 'claims'); full[st] = {c: dict(zip(IDS[st], maxsims(q[b[i]:b[i + 1]], v, a).sum(0).tolist())) for i, c in enumerate(QS[st])}
    R[m] = {st: {c: sorted(x.items(), key=lambda y: -y[1])[:1000] for c, x in full[st].items()} for st in D}; R[f'bm25, then {m}'] = {st: after(R['bm25'][st], full[st]) for st in D}; R[f'bge, then {m}'] = {st: after(R['bge'][st], full[st]) for st in D}
    R[f'{m}, no blanks'] = {st: late(st, m, keep=lambda t: t != MASK) for st in D}; print(m, flush=True)
for m in ('splade', 'splade-doc'): R[m] = {st: dot(st, m) for st in D}
# ---- the rerankers: the world's saved scores for the 300, lesson 8's for the 320 and NFCorpus, card.py's for bge-small's first 100
def pairs(p):
    o = {}
    for q, d, x in (json.load(open(p)) if isinstance(p, str) else p): o.setdefault(q, {})[d] = x
    return o
for k, w in (('small reranker', 'ce-minilm'), ('large reranker', 'qwen3-rr')):
    l8 = {x: pairs(os.path.expanduser(f'~/kb_data/rag/l8/{x}_{k.split()[0]}.json')) for x in ('new', 'food')}; R[f'bm25, then {k}'] = {'scifact': {**W.run('scifact', f'bm25+{w}'), **after({q: R['bm25']['scifact'][q] for q in NEW}, l8['new'])}, 'nfcorpus': after(R['bm25']['nfcorpus'], l8['food'])}
g = json.load(open(f'{L9}/bge_small_reranker.json')); R['bge, then small reranker'] = {st: after({q: l[:100] for q, l in R['bge'][st].items()}, pairs(g[st])) for st in D}; R['qwen3, then large reranker'] = {'scifact': W.run('scifact', 'qwen3+qwen3-rr')}
# ---- compression: the nearest of 16,384 centres, plus a remainder of 1, 2 or 4 bits a number (ColBERTv2's scheme: cut points at the quantiles of the remainders, each bucket worth its mean)
def squeeze(st, m, bits, C=None):
    import faiss; faiss.omp_set_num_threads(4); v, a, _ = tokens(st, m, 'docs'); k = 2 ** int(np.log2(16 * np.sqrt(len(v))))
    if C is None: km = faiss.Kmeans(v.shape[1], k, niter=8, seed=0, spherical=True, max_points_per_centroid=64, verbose=False); km.train(v); C = km.centroids
    ix = faiss.IndexFlatIP(v.shape[1]); ix.add(C); _, c = ix.search(v, 1); c = c[:, 0]; near = C[c]
    if bits == 0: return near / np.linalg.norm(near, axis=1, keepdims=True), C, {}
    r = v - near; sam = r[np.random.default_rng(0).choice(len(r), 100000, replace=False)].ravel(); n = 2 ** bits; cut = np.quantile(sam, np.arange(1, n) / n); b = np.searchsorted(cut, sam); val = np.array([sam[b == i].mean() for i in range(n)], np.float32)
    x = near + val[np.searchsorted(cut, r)]; x /= np.linalg.norm(x, axis=1, keepdims=True)
    size = {'vectors': len(v), 'centres': k, 'bytes a vector': 4 + v.shape[1] * bits // 8, 'bytes an abstract': r4((4 + v.shape[1] * bits / 8) * len(v) / (len(a) - 1)), 'MB with the centres': r4((len(v) * (4 + v.shape[1] * bits / 8) + k * v.shape[1] * 2) / 1e6), 'cosine with the full vector, mean': r4((x * v).sum(1).mean())}; return x, C, size
out = {'compressed': {}}
for m in ('small', 'v2'):
    C = {}
    for bits in (0, 1, 2, 4):
        n = f'{m}, {bits} bit' if bits else f'{m}, centres only'; R[n] = {}
        for st in D: X, C[st], z = squeeze(st, m, bits, C.get(st)); R[n][st] = late(st, m, X); out['compressed'][f'{n}, {st}'] = z
        print(n, out['compressed'][f'{n}, scifact'], flush=True)
M = {n: {'scifact': {q: one(l, q, 'scifact') for q, l in r['scifact'].items()}, 'nfcorpus': {q: one(l, q, 'nfcorpus') for q, l in r.get('nfcorpus', {}).items()}} for n, r in R.items()}
val = lambda n, k, m: np.array([M[n]['nfcorpus' if k == 'food' else 'scifact'][q][m] for q in SETS[k]]); has = lambda n, k: all(q in M[n]['nfcorpus' if k == 'food' else 'scifact'] for q in SETS[k])
out['means'] = {k: {n: {'first three': int(val(n, k, 'hit@3').sum()), **{m: r4(val(n, k, m).mean()) for m in ('ndcg@10', 'hit@3', 'recall@10', 'recall@100', 'mrr@10')}} for n in R if has(n, k)} for k in SETS}
out['places'] = {c: {n: {d: ([x for x, _ in r['scifact'][c]].index(d) + 1 if d in [x for x, _ in r['scifact'][c]] else None) for d in s.rel[c]} for n, r in R.items() if c in r['scifact']} for c in ('1024', '1379', '1088')}
# ---- ranges as in lesson 7
def groups(qs):
    up = {}
    def top(x):
        while up.setdefault(x, x) != x: x = up[x]
        return x
    for q in qs:
        for x in s.rel[q]: up[top(('d', x))] = top(('q', q))
    j = {}; return np.array([j.setdefault(top(('q', q)), len(j)) for q in qs])
def draws(qs): j = groups(qs); k = j.max() + 1; g = np.random.default_rng(0); return np.stack([np.bincount(g.integers(0, k, k), minlength=k)[j] for _ in range(10000)]).astype(float)
DR = {k: draws(SETS[k]) for k in ('188', '300', '320')}; r6 = lambda x: round(float(x), 6)
def minus(b, a, k, m):
    x = val(b, k, m) - val(a, k, m); p = W.paired(np.zeros(len(x)), x); o = {'diff': r6(x.mean()), 'plain': [p['low'], p['high']], 'up': int((x > 1e-9).sum()), 'down': int((x < -1e-9).sum())}
    if k in DR: v = DR[k] @ x / DR[k].sum(1); o['linked'] = [r6(np.percentile(v, 2.5)), r6(np.percentile(v, 97.5))]
    return o
PAIRS = [('small', x) for x in ('bge', 'minilm', 'bm25', 'qwen3', 'v2')] + [('v2', x) for x in ('bge', 'minilm', 'bm25')] + [(f'bm25, then {m}', x) for m in ('small', 'v2') for x in (m, 'bm25', 'bm25, then small reranker', 'bm25, then large reranker')] + [(f'bge, then {m}', x) for m in ('small', 'v2') for x in (m, 'bge')]
PAIRS += [(f'{m}, {b}', m) for m in ('small', 'v2') for b in ('no blanks', 'centres only', '1 bit', '2 bit', '4 bit')] + [(m, x) for m in ('splade', 'splade-doc') for x in ('bm25', 'bge', 'minilm', 'small')] + [('splade-doc', 'splade'), ('bge, then small reranker', 'bge'), ('bge, then small reranker', 'small'), ('bm25, then small reranker', 'small'), ('qwen3, then large reranker', 'small'), ('bm25, then large reranker', 'small'), ('bge, then small', 'bge, then small reranker')]
out['paired'] = {k: {f'{b} minus {a}': {m: minus(b, a, k, m) for m in ('ndcg@10', 'hit@3')} for b, a in PAIRS if has(a, k) and has(b, k)} for k in SETS}
json.dump(out, open(f'{enc.H}/out.json', 'w'), indent=1); json.dump({n: {st: {q: [[d, round(x, 5)] for d, x in l[:100]] for q, l in r.items()} for st, r in R[n].items()} for n in R}, open(f'{L9}/runs.json', 'w'))
for k in SETS: print(k, {n: (v['first three'], v['ndcg@10']) for n, v in out['means'][k].items()})
