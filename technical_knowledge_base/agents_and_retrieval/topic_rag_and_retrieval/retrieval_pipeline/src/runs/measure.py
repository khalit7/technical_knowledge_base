"""Every number of lesson 7 (PLAN.md). CPU, a few minutes; needs the world's data ($RAGW).
  OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B measure.py     writes out.json
fuse.py is the code shown on the page; its RRF must give the world's saved runs, its weighted sum must agree with the array form used here."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [H, f'{T}/src/world', f'{T}/src/lesson0', f'{T}/embedding_models/src/runs']
import numpy as np, ragw as W, fuse, training_claims as TC
s = W.scifact(); new = TC.sets()[2]; assert len(new) == 320; r4 = lambda x: round(float(x), 4); out = {}; GRID = np.round(np.arange(0, 1.0001, .05), 2); MODELS = ('minilm', 'bge', 'qwen3'); MS = ('hit@3', 'recall@3', 'ndcg@10', 'recall@10', 'recall@100', 'mrr@10')
SETS = {'188': s.answerable, '300': s.test, '320': new}; ALL = list(dict.fromkeys(s.test + new))

# ---- the lists: the world's saved runs for the test claims, the same search for the 320
bm = W.BM25(s.texts); R = {'bm25': {**W.run('scifact', 'bm25'), **{q: bm.search(s.claims[q], 1000) for q in new}}}
assert all([d for d, _ in bm.search(s.claims[q], 1000)] == [d for d, _ in R['bm25'][q]] for q in s.test)
for n in MODELS:
    d, X = W.vectors('scifact', n, 'docs'); qi, Q = W.vectors('scifact', n, 'claims'); at = {q: i for i, q in enumerate(qi)}
    R[n] = {**W.run('scifact', n), **dict(zip(new, W.search(Q[[at[q] for q in new]], X, d, 1000)))}
def no_network():
    """Lesson 3's MiniLM without its network (embedding_models/src/runs/measure.py, static): the mean of the pieces' starting rows."""
    m = W.encoder('minilm'); tok = m.tokenizer; bert = m[0].model if hasattr(m[0], 'model') else m[0].auto_model; E = bert.embeddings.word_embeddings.weight.detach().numpy(); u = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
    f = lambda ts: u(np.stack([E[i[1:-1]].mean(0) for i in tok(list(ts), truncation=True, max_length=256)['input_ids']])); return dict(zip(ALL, W.search(f([s.claims[q] for q in ALL]), f(s.texts.values()), list(s.texts), 1000)))
R['no network'] = no_network(); R['reordered'] = W.run('scifact', 'bm25+qwen3-rr')
ids = lambda l: [d for d, _ in l]
def rrf(a, b, q, k=60): return ids(W.rrf([ids(R[a][q]), ids(R[b][q])], k))
def stretched(l): v = np.array([x for _, x in l]); return (v - v.min()) / ((v.max() - v.min()) or 1)
def pair(a, b, q):
    """Union of two lists with both stretched scores."""
    A, B = R[a][q], R[b][q]; i = {}; [i.setdefault(d, len(i)) for d in ids(A) + ids(B)]; x, y = np.zeros(len(i)), np.zeros(len(i)); x[[i[d] for d in ids(A)]] = stretched(A); y[[i[d] for d in ids(B)]] = stretched(B); return list(i), x, y
def mix(P, w): n, x, y = P; return [n[j] for j in np.argsort(-((1 - w) * x + w * y), kind='stable')[:100]]
one = lambda l, q: W.one(l, s.rel[q])
M = {n: {q: one(ids(R[n][q]), q) for q in (s.test if n == 'reordered' else ALL)} for n in R}
for n in MODELS: M['rrf-' + n] = {q: one(rrf('bm25', n, q), q) for q in ALL}; assert all(rrf('bm25', n, q) == ids(W.run('scifact', 'rrf-' + n)[q]) for q in s.test[:50])
for q in s.test[:20]: assert [d for d, _ in fuse.rrf([ids(R['bm25'][q]), ids(R['minilm'][q])])[:100]] == rrf('bm25', 'minilm', q)

# ---- ranges: lesson 2's method (plain; claims that share a marked abstract drawn together)
def groups(qs):
    up = {}
    def top(x):
        while up.setdefault(x, x) != x: x = up[x]
        return x
    for q in qs:
        for x in s.rel[q]: up[top(('d', x))] = top(('q', q))
    j = {}; return np.array([j.setdefault(top(('q', q)), len(j)) for q in qs])
def draws(qs): j = groups(qs); k = j.max() + 1; g = np.random.default_rng(0); return np.stack([np.bincount(g.integers(0, k, k), minlength=k)[j] for _ in range(10000)]).astype(float)
DR = {k: draws(v) for k, v in SETS.items()}
r6 = lambda v: round(float(v), 6)   # differences keep six digits, so that rounding them to three on the page rounds only once
def minus(b, a, k, m):
    x = np.array([M[b][q][m] - M[a][q][m] for q in SETS[k]]); v = DR[k] @ x / DR[k].sum(1); p = W.paired(np.zeros(len(x)), x); return {'diff': r6(x.mean()), 'plain': [p['low'], p['high']], 'linked': [r6(np.percentile(v, 2.5)), r6(np.percentile(v, 97.5))], 'up': int((x > 1e-9).sum()), 'down': int((x < -1e-9).sum())}

# ---- weights: one table of nDCG@10 per claim and w, for each pair
def table(a, b, qs):
    t = np.zeros((len(qs), len(GRID)))
    for i, q in enumerate(qs):
        P = pair(a, b, q)
        for j, w in enumerate(GRID): t[i, j] = one(mix(P, w), q)['ndcg@10']
    return t
def choose(mean): mean = np.round(np.atleast_2d(mean), 9); best = mean == mean.max(1, keepdims=True); return np.where(best, abs(GRID - .5)[None], 9).argmin(1)
out['weight'] = {}
for n in MODELS + ('no network',):
    tr, te = table('bm25', n, new), table('bm25', n, s.answerable); al = table('bm25', n, s.test); j = int(choose(tr.mean(0))[0]); w = float(GRID[j]); M['w-' + n] = {q: one(mix(pair('bm25', n, q), w), q) for q in ALL}
    if n == 'no network': M['rrf-no network'] = {q: one(rrf('bm25', n, q), q) for q in ALL}
    rr = np.mean([M['rrf-' + n][q]['ndcg@10'] for q in s.answerable]); o = out['weight'][n] = {'chosen on the 320': w, 'nDCG@10 on the 320 by w': dict(zip(map(str, GRID), map(r4, tr.mean(0)))), 'on the 188 by w': dict(zip(map(str, GRID), map(r4, te.mean(0)))), 'on the 300 by w': dict(zip(map(str, GRID), map(r4, al.mean(0)))), 'best on the 188 (cheating)': float(GRID[int(choose(te.mean(0))[0])]), 'settling': {}}
    g = np.random.default_rng(0); mt = te.mean(0)
    for k in (10, 30, 100, 300):
        c = choose(np.stack([tr[g.integers(0, 320, k)].mean(0) for _ in range(2000)])); ws, sc = GRID[c], mt[c]; o['settling'][k] = {'w': [r4(np.percentile(ws, p)) for p in (5, 25, 50, 75, 95)], 'nDCG@10 on the 188': [r4(np.percentile(sc, p)) for p in (5, 50, 95)], 'mean': r4(sc.mean()), 'share below RRF': r4((sc < rr - 1e-9).mean()), 'how often each w': {str(x): int((ws == x).sum()) for x in GRID}}
q = s.test[0]; assert [d for d, _ in fuse.weighted(dict(R['bm25'][q]), dict(R['minilm'][q]), .5)[:10]] == mix(pair('bm25', 'minilm', q), .5)[:10]

M['rrf-reordered+minilm'] = {q: one(rrf('reordered', 'minilm', q), q) for q in s.test}
means = lambda k: {n: {'first three': sum(M[n][q]['hit@3'] for q in SETS[k]), **{m: r4(np.mean([M[n][q][m] for q in SETS[k]])) for m in MS}} for n in M if all(q in M[n] for q in SETS[k])}
out['means'] = {k: means(k) for k in SETS}; num = json.load(open(f'{W.HERE}/numbers.json'))['retrieval']['values']['scifact']
for k, g in (('300', 'all'), ('188', 'answerable')):
    for n in ('bm25', *MODELS, *('rrf-' + x for x in MODELS)):
        for m in MS: assert abs(out['means'][k][n][m] - num[g][n][m]) < 1e-4, (k, n, m)
C = [(x, y) for n in MODELS for x, y in ((n, 'bm25'), ('rrf-' + n, 'bm25'), ('rrf-' + n, n), ('w-' + n, 'rrf-' + n), ('w-' + n, 'bm25'), ('w-' + n, n))] + [('rrf-no network', 'bm25'), ('w-no network', 'bm25'), ('no network', 'bm25'), ('rrf-reordered+minilm', 'reordered')]
out['paired'] = {k: {f'{b} minus {a}': {m: minus(b, a, k, m) for m in ('hit@3', 'recall@3', 'ndcg@10', 'recall@100')} for b, a in C if a != 'reordered' or k != '320'} for k in SETS}
out['k'] = {k: {n: {str(c): {m: r4(np.mean([v[m] for v in V])) for m in ('hit@3', 'ndcg@10')} for c in (0, 1, 10, 30, 60, 100, 300, 1000) for V in [[one(rrf('bm25', n, q, c), q) for q in SETS[k]]]} for n in MODELS} for k in ('320', '188')}
def agree(n, qs):
    c = {'in both': [0, 0], 'words only': [0, 0], 'meaning only': [0, 0]}
    for q in qs:
        a, b = set(ids(R['bm25'][q])[:10]), set(ids(R[n][q])[:10])
        for k, v in (('in both', a & b), ('words only', a - b), ('meaning only', b - a)): c[k][0] += len(v & set(s.rel[q])); c[k][1] += len(v)
    return {k: {'marked': a, 'abstracts': b, 'share': r4(a / b)} for k, (a, b) in c.items()}
out['agreement, first tens'] = {k: {n: agree(n, SETS[k]) for n in MODELS} for k in SETS}
def two(n, k): h = lambda x, q: M[x][q]['hit@3'] > 0; Q = SETS[k]; return {'both': sum(h('bm25', q) and h(n, q) for q in Q), 'words only': sum(h('bm25', q) and not h(n, q) for q in Q), 'meaning only': sum(h(n, q) and not h('bm25', q) for q in Q), 'neither': sum(not h(n, q) and not h('bm25', q) for q in Q), **{x: {'kept or gained, of the claims that': {'both': sum(h(x + n, q) and h('bm25', q) and h(n, q) for q in Q), 'words only': sum(h(x + n, q) and h('bm25', q) and not h(n, q) for q in Q), 'meaning only': sum(h(x + n, q) and h(n, q) and not h('bm25', q) for q in Q), 'neither': sum(h(x + n, q) and not h(n, q) and not h('bm25', q) for q in Q)}} for x in ('rrf-', 'w-')}}
out['first three'] = {k: {n: two(n, k) for n in MODELS} for k in SETS}
json.dump(out, open(f'{H}/out.json', 'w'), indent=1); print('wrote out.json')
