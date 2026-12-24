"""Every number of the lesson "Is this ranking any good?". CPU only, about a minute; needs the world's data ($RAGW) and its saved rankings.
  OMP_NUM_THREADS=4 HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B measure.py      writes out.json
Checks as it goes: rank.py (the code on the page) against the world's metrics (which are checked against trec_eval), and the means against numbers.json."""
import itertools, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, f'{H}/../../../src/world', f'{H}/../../../src/lesson0']
import numpy as np, ragw as W, rank as R
s = W.scifact(); num = json.load(open(f'{W.HERE}/numbers.json')); tiny = json.load(open(f'{W.HERE}/out/tiny.json')); out = {}; r4 = lambda x: round(float(x), 4)
SETS = {'300': s.test, '188': s.answerable}; NAMES = ['bm25', 'minilm', 'bge', 'qwen3', 'rrf-minilm', 'rrf-bge', 'rrf-qwen3', 'bm25+ce-minilm', 'rrf-minilm+ce-minilm', 'bm25+qwen3-rr']
MS = ['hit@1', 'hit@3', 'recall@3', 'precision@3', 'recall@10', 'precision@10', 'recall@100', 'mrr@10', 'ndcg@10']
run = {n: {q: [d for d, _ in l] for q, l in W.run('scifact', n).items()} for n in NAMES}
M = {n: {q: W.one(run[n][q], s.rel[q]) for q in s.test} for n in NAMES}
def four(ranked, marked, k=10):
    """The page's metrics of one row, by the page's own code; the world's metrics must agree."""
    m = {**{f'recall@{j}': R.recall(ranked, marked, j) for j in (1, 3, 5, 10)}, **{f'precision@{j}': R.precision(ranked, marked, j) for j in (1, 3, 5, 10)}, 'rr@10': R.reciprocal_rank(ranked, marked), 'ndcg@10': R.ndcg(ranked, marked)}
    w = W.one(ranked, {d: 1 for d in marked})
    for a, b in m.items(): assert abs(b - w[a.replace('rr@10', 'mrr@10')]) < 1e-12, a
    return {a: r4(b) for a, b in m.items()}
dcg = lambda g: sum(x / math.log2(i + 1) for i, x in enumerate(g, 1))

# ---- one claim, two rows
c = '1379'; row = run['bm25'][c]; mk = set(s.rel[c]); t = [d for d, _ in tiny['claims']['birth-weight']['ranking']['bm25']]
out['tiny row'] = {'claim': s.claims[c], 'ranked': t, 'marked': ['newborn'], 'bm25': four(t, {'newborn'}), 'minilm': four([d for d, _ in tiny['claims']['birth-weight']['ranking']['minilm']], {'newborn'}), 'minilm ranked': [d for d, _ in tiny['claims']['birth-weight']['ranking']['minilm']]}
where = lambda l, ds: sorted(l.index(d) + 1 for d in ds)
def show(n): l = run[n][c]; return {'marked at': where(l, mk), 'the hole at': l.index('5487448') + 1, 'metrics': four(l, mk), 'with the hole marked': four(l, mk | {'5487448'}), 'dcg': r4(dcg([d in mk for d in l[:10]]))}
out['full row'] = {'ten': [{'rank': i, 'abstract': d, 'title': s.docs[d]['title'], 'marked': d in mk} for i, d in enumerate(row[:10], 1)], 'marked': {d: {'title': s.docs[d]['title'], 'rank': row.index(d) + 1, 'evidence': bool(s.evidence[c].get(d))} for d in mk}, 'ideal dcg': r4(dcg([1] * len(mk))), 'ideal dcg, five': r4(dcg([1] * 5)), 'by ranker': {n: show(n) for n in NAMES}}
out['discounts'] = {i: r4(1 / math.log2(i + 1)) for i in (1, 2, 3, 4, 5, 6, 10, 36, 100)}
sw = lambda a, b: [row[b - 1] if i == a - 1 else row[a - 1] if i == b - 1 else d for i, d in enumerate(row)]
out['swaps'] = {f'{a} and {b}': four(sw(a, b), mk) for a, b in ((2, 3), (3, 5), (3, 4), (5, 9), (4, 5), (1, 3), (1, 5), (10, 11))}
out['hole text'] = s.docs['5487448']['text'][:120]; out['hole marked for'] = [q for q in s.rel if '5487448' in s.rel[q]]

# ---- the library
mean = lambda n, ids, m: float(np.mean([M[n][q][m] for q in ids]))
out['means'] = {k: {n: {m: r4(mean(n, ids, m)) for m in MS} for n in NAMES} for k, ids in SETS.items()}
for k, g in (('300', 'all'), ('188', 'answerable')):
    T = {**num['retrieval']['values']['scifact'][g], **num['rerank']['values'][g]}
    for n in NAMES:
        for m in MS: assert abs(out['means'][k][n][m] - T[n][m]) < 1e-4, (k, n, m)
out['best possible'] = {k: {m: r4(np.mean([min(len(s.rel[q]), j) / (j if m[0] == 'p' else len(s.rel[q])) for q in ids])) for m, j in (('precision@3', 3), ('precision@10', 10), ('recall@3', 3))} for k, ids in SETS.items()}
out['marks'] = {k: {str(j): sum(len(s.rel[q]) == j for q in ids) for j in range(1, 6)} for k, ids in SETS.items()}
out['bm25 first marked at'] = {k: {**{str(j): sum((round(1 / M['bm25'][q]['mrr@10']) if M['bm25'][q]['mrr@10'] else 0) == j for q in ids) for j in range(1, 11)}, 'not in the ten': sum(M['bm25'][q]['mrr@10'] == 0 for q in ids)} for k, ids in SETS.items()}
nev = [q for q in s.test if q not in set(s.answerable)]; out['the 112'] = {n: {m: r4(mean(n, nev, m)) for m in MS} for n in ('bm25', 'minilm')}
def pair(b, a, ids, ms=MS): return {m: W.paired([M[a][q][m] for q in ids], [M[b][q][m] for q in ids]) for m in ms}
out['paired'] = {k: {f'{b} minus {a}': pair(b, a, ids) for b, a in (('minilm', 'bm25'), ('bge', 'bm25'), ('qwen3', 'bm25'), ('qwen3', 'bge'), ('rrf-minilm', 'bm25'), ('bm25+qwen3-rr', 'rrf-minilm'), ('bm25+qwen3-rr', 'bm25'))} for k, ids in SETS.items()}
assert all(set(run['bm25+qwen3-rr'][q][:100]) == set(run['bm25'][q][:100]) for q in s.test)   # a reranker only reorders
d = np.array([M['minilm'][q]['ndcg@10'] - M['bm25'][q]['ndcg@10'] for q in s.answerable]); out['minilm minus bm25, nDCG@10, the 188'] = {'higher': int((d > 1e-9).sum()), 'lower': int((d < -1e-9).sum()), 'the same': int((abs(d) <= 1e-9).sum()), 'mean': r4(d.mean()), 'each, sorted': [round(float(x), 3) for x in sorted(d)]}
a, b = (np.array([M[n][q]['ndcg@10'] for q in s.answerable]) for n in ('bm25', 'minilm')); one = lambda x: r4(1.96 * x.std(ddof=1) / len(x) ** .5); out['half widths, nDCG@10, the 188'] = {'bm25 alone': one(a), 'minilm alone': one(b), 'the paired difference': one(b - a), 'if the claims were not paired': r4(1.96 * ((a.var(ddof=1) + b.var(ddof=1)) / len(a)) ** .5)}
# claims on which two measures disagree about the same two lists
dis = [q for q in s.answerable if (M['minilm'][q]['mrr@10'] - M['bm25'][q]['mrr@10']) * (M['minilm'][q]['recall@10'] - M['bm25'][q]['recall@10']) < 0]; out['claims where reciprocal rank and recall@10 disagree, bm25 and minilm'] = len(dis)
# how many pairs of rankings change places between two measures, and how many do so with both intervals clear
pairs = list(itertools.combinations(NAMES, 2)); swap = {}
for k, ids in SETS.items():
    P = {p: pair(p[1], p[0], ids, ['recall@3', 'recall@100', 'mrr@10', 'ndcg@10']) for p in pairs}; sg = lambda v: 1 if v['low'] > 0 else -1 if v['high'] < 0 else 0
    swap[k] = {'pairs': len(pairs), 'nDCG@10 and recall@3 order them differently': sum(v['ndcg@10']['diff'] * v['recall@3']['diff'] < 0 for v in P.values()), 'nDCG@10 and recall@100': sum(v['ndcg@10']['diff'] * v['recall@100']['diff'] < 0 for v in P.values()),
               'any two measures, both clear': [f'{b} minus {a}' for (a, b), v in P.items() if {1, -1} <= {sg(x) for x in v.values()}]}
out['changing places'] = swap
out['the 112, reordered minus joined'] = pair('bm25+qwen3-rr', 'rrf-minilm', nev, ['recall@3', 'recall@100', 'ndcg@10'])
r100 = [M['bm25+qwen3-rr'][q]['recall@100'] - M['rrf-minilm'][q]['recall@100'] for q in s.answerable]; out['recall@100 differs, of the 188'] = {'reordered lower': sum(x < 0 for x in r100), 'reordered higher': sum(x > 0 for x in r100)}
# ties as trec_eval breaks them: by score, then by the larger document id
rf = W.run('scifact', 'rrf-minilm'); tr = {q: W.one([d for d, _ in sorted(rf[q], key=lambda x: (x[1], x[0]), reverse=True)], s.rel[q]) for q in s.test}
out['the joined list with trec_eval ties, nDCG@10'] = {k: {'mean': r4(np.mean([tr[q]['ndcg@10'] for q in ids])), 'reordered minus joined': W.paired([tr[q]['ndcg@10'] for q in ids], [M['bm25+qwen3-rr'][q]['ndcg@10'] for q in ids])} for k, ids in SETS.items()}

# ---- the planned second look (PLAN_fresh_claims.md)
from training_claims import sets
_, _, fresh, _ = sets(); assert len(fresh) == 320
bm = W.BM25(s.texts); L = {'bm25': {q: [d for d, _ in bm.search(s.claims[q], 1000)] for q in fresh}}
for n in ('minilm', 'bge', 'qwen3'):
    ids, X = W.vectors('scifact', n, 'docs'); qi, Q = W.vectors('scifact', n, 'claims'); at = {q: i for i, q in enumerate(qi)}; f = W.search(Q[[at[q] for q in fresh]], X, ids); L[n] = {q: [d for d, _ in l] for q, l in zip(fresh, f)}
    chk = W.search(Q[[at[q] for q in s.test[:40]]], X, ids); assert [[d for d, _ in l[:10]] for l in chk] == [run[n][q][:10] for q in s.test[:40]], n
F = {n: {q: W.one(l[q], s.rel[q]) for q in fresh} for n, l in L.items()}
up = {}
def top(x):
    while up.setdefault(x, x) != x: x = up[x]
    return x
for q in fresh:
    for x in s.rel[q]: up[top(('d', x))] = top(('q', q))
g = {}; g = np.array([g.setdefault(top(('q', q)), len(g)) for q in fresh]); k = g.max() + 1; rg = np.random.default_rng(0); w = np.stack([np.bincount(rg.integers(0, k, k), minlength=k)[g] for _ in range(10000)]).astype(float)
def linked(b, a, m): x = np.array([F[b][q][m] - F[a][q][m] for q in fresh]); lo, hi = np.percentile(w @ x / w.sum(1), [2.5, 97.5]); return {'diff': r4(x.mean()), 'low': r4(lo), 'high': r4(hi)}
out['fresh claims'] = {'claims': len(fresh), 'groups': int(k), 'means': {n: {m: r4(np.mean([F[n][q][m] for q in fresh])) for m in MS} for n in F}, 'paired': {f'{b} minus {a}': {m: linked(b, a, m) for m in MS} for b, a in (('minilm', 'bm25'), ('qwen3', 'bge'))}}

# the 188 with linked claims drawn together, and (not planned) the 188 and the 320 as one set
def linked_set(qs, val):
    up.clear()
    for q in qs:
        for x in s.rel[q]: up[top(('d', x))] = top(('q', q))
    j = {}; j = np.array([j.setdefault(top(('q', q)), len(j)) for q in qs]); k = j.max() + 1; rg = np.random.default_rng(0); w = np.stack([np.bincount(rg.integers(0, k, k), minlength=k)[j] for _ in range(10000)]).astype(float); x = np.array(val); lo, hi = np.percentile(w @ x / w.sum(1), [2.5, 97.5])
    return {'claims': len(qs), 'groups': int(k), 'diff': r4(x.mean()), 'low': r4(lo), 'high': r4(hi)}
both = {**{q: M['minilm'][q]['ndcg@10'] - M['bm25'][q]['ndcg@10'] for q in s.answerable}, **{q: F['minilm'][q]['ndcg@10'] - F['bm25'][q]['ndcg@10'] for q in fresh}}; assert len(both) == 508
out['minilm minus bm25, nDCG@10, linked claims together'] = {'the 188': linked_set(s.answerable, [both[q] for q in s.answerable]), 'the 188 and the 320, not planned': linked_set(list(both), list(both.values()))}

out['reordered minus joined, linked claims together, the 188'] = {m: linked_set(s.answerable, [M['bm25+qwen3-rr'][q][m] - M['rrf-minilm'][q][m] for q in s.answerable]) for m in ('recall@3', 'ndcg@10', 'recall@10', 'recall@100')}
out['the 112, reordered minus joined, linked claims together'] = {m: linked_set(nev, [M['bm25+qwen3-rr'][q][m] - M['rrf-minilm'][q][m] for q in nev]) for m in ('ndcg@10', 'recall@100')}

# ---- Advanced
ap = lambda l, rel: sum((sum(x in rel for x in l[:i]) / i) for i, x in enumerate(l, 1) if x in rel) / len(rel)
out['average precision'] = {'tiny': r4(ap(t, {'newborn'})), 'full row': r4(ap(row, mk)), 'terms': [f'{j}/{i}' for j, i in enumerate(where(row, mk), 1)], **{f'MAP, bm25, the {k}': r4(np.mean([ap(run['bm25'][q], set(s.rel[q])) for q in ids])) for k, ids in SETS.items()}, **{f'MAP, minilm, the {k}': r4(np.mean([ap(run['minilm'][q], set(s.rel[q])) for q in ids])) for k, ids in SETS.items()}}
def dcg02(g, b=2): t, o = 0, []; [o.append(t := t + (x if i < b else x / math.log(i, b))) for i, x in enumerate(g, 1)]; return [round(v, 2) for v in o]
out['dcg of 2002'] = {'example': dcg02([3, 2, 3, 0, 0, 1, 2, 2, 3, 0]), 'full row': dcg02([int(d in mk) for d in row[:10]])[-1], 'same, common form': r4(dcg([int(d in mk) for d in row[:10]]))}
nf = W.nfcorpus(); f2 = {}
for n in ('bm25', 'minilm', 'bge', 'qwen3'):
    l = W.run('nfcorpus', n); lin, ex = [], []
    for q in nf.test:
        g_ = [nf.rel[q].get(d, 0) for d, _ in l[q][:10]]; best = sorted(nf.rel[q].values(), reverse=True)[:10]; e = lambda v: [2 ** x - 1 for x in v]; lin.append(dcg(g_) / dcg(best)); ex.append(dcg(e(g_)) / dcg(e(best)))
    f2[n] = {'gain = grade': r4(np.mean(lin)), 'gain = 2^grade - 1': r4(np.mean(ex))}
out['nfcorpus, two gains'] = f2
nd = {n: [W.one([d for d, _ in l[q]], nf.rel[q])['ndcg@10'] for q in nf.test] for n, l in ((n, W.run('nfcorpus', n)) for n in ('bge', 'qwen3'))}; out['nfcorpus, qwen3 minus bge, nDCG@10'] = W.paired(nd['bge'], nd['qwen3'])
out['fuhr'] = {'a at 1, 2, 4': r4((1 + 1 / 2 + 1 / 4) / 3), 'b at 2, 2, 2': .5, 'mean rank': [r4(7 / 3), 2]}
rg = np.random.default_rng(0); cand = ['bm25', 'minilm', 'bge', 'qwen3']; Y = np.array([[M[n][q]['ndcg@10'] for q in s.test] for n in cand]); win = Y.mean(1).argmax(); sub = {}
for n_ in (25, 50, 100, 200): sub[n_] = r4(np.mean([Y[:, rg.choice(300, n_, replace=False)].mean(1).argmax() == win for _ in range(2000)]))
out['subsets of the 300 that pick the same winner'] = {'winner': cand[win], 'lead over the next': r4(np.sort(Y.mean(1))[-1] - np.sort(Y.mean(1))[-2]), **sub}
w_ = num['answers']['values']; out['wren'] = {h: w_['by how'][h]['right of 188'] for h in ('bm25', 'rrf-minilm')} | {'paired': w_['paired on the 188']['bm25 to rrf-minilm']['share right, difference'], 'hit@3 of 188': {n: round(188 * mean(n, s.answerable, 'hit@3')) for n in ('bm25', 'rrf-minilm')}}
tc = {k: W.one([d for d, _ in v['ranking']['bm25']], {m: 1 for m in (('jail',), ('newborn',), ('twins',))[i]}) for i, (k, v) in enumerate((k, tiny['claims'][k]) for k in ('self-harm', 'birth-weight', 'obesity'))}
out['tiny means, bm25'] = {m: r4(np.mean([v[m] for v in tc.values()])) for m in ('hit@3', 'recall@3', 'mrr@10', 'ndcg@10')} | {'reciprocal ranks': {k: r4(v['mrr@10']) for k, v in tc.items()}}
json.dump(out, open(f'{H}/out.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps({k: v for k, v in out.items() if k not in ('means',)}, indent=0, ensure_ascii=False).replace('\n', ' ')[:14000])
