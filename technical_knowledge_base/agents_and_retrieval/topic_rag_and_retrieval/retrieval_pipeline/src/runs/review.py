"""Runs added after the first review of the lesson (not in PLAN.md; the page calls them "added after review"). CPU, about four minutes. Writes review.json.
  OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B review.py
k = 1 and 5 against 60 for all three models; the settling of the weight with the test claims redrawn too; merging before against after the reordering model; how long BM25's lists are; which claims wren's answers gain and lose; the 112 claims that no abstract settles."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
import numpy as np, measure as L, ragw as W   # measure sets the paths
s, R, M = L.s, L.R, L.M; out = {}
for n in L.MODELS:
    for k in (1, 5): M[f'k{k}-{n}'] = {q: L.one(L.rrf('bm25', n, q, k), q) for q in L.ALL}
out['k against 60'] = {st: {f'k = {k}, {n}': {'first three': [int(sum(M[x][q]['hit@3'] for q in L.SETS[st])) for x in (f'k{k}-{n}', 'rrf-' + n)], **{m: L.minus(f'k{k}-{n}', 'rrf-' + n, st, m) for m in ('ndcg@10', 'hit@3')}} for n in L.MODELS for k in (1, 5)} for st in ('188', '320')}
# the weight chosen on few claims, then scored on the 188 as they are, and on 188 drawn again from them
tr, te = (L.table('bm25', 'minilm', c) for c in (L.new, s.answerable)); rr = np.array([M['rrf-minilm'][q]['ndcg@10'] for q in s.answerable]); g = np.random.default_rng(1); out['settling, test claims drawn again too'] = {}
for k in (10, 30, 100, 300):
    w = L.choose(np.stack([tr[g.integers(0, 320, k)].mean(0) for _ in range(4000)])); d = [(lambda i: (te[i, j] - rr[i]).mean())(g.integers(0, 188, 188)) for j in w]
    out['settling, test claims drawn again too'][k] = {'share below RRF, the 188 fixed': round(float((te.mean(0)[w] < rr.mean() - 1e-9).mean()), 4), 'share below RRF, the 188 drawn again': round(float((np.array(d) < 0).mean()), 4)}
# the same with claims that cite the same abstract drawn together, for tuning (whole groups until k claims are reached, on average) and for testing
gt, ga = L.groups(L.new), L.groups(s.answerable); nt, na = gt.max() + 1, ga.max() + 1; both = out['settling, linked claims drawn together'] = {}
for k in (10, 30, 100, 300):
    m = round(k * nt / 320); f, d = [], []
    for _ in range(4000):
        c = np.bincount(g.integers(0, nt, m), minlength=nt)[gt].astype(float); j = L.choose((c @ tr / c.sum()))[0]; f.append(te.mean(0)[j] < rr.mean() - 1e-9); c = np.bincount(g.integers(0, na, na), minlength=na)[ga].astype(float); d.append(c @ (te[:, j] - rr) / c.sum() < 0)
    both[k] = {'share below RRF, the 188 fixed': round(float(np.mean(f)), 4), 'share below RRF, the 188 drawn again': round(float(np.mean(d)), 4)}
# merge first and reorder the hundred, or reorder first and merge afterwards
R['first'] = W.run('scifact', 'rrf-minilm+qwen3-rr'); M['first'] = {q: L.one(L.ids(R['first'][q]), q) for q in s.test}
out['merge first, then reorder'] = {'first three, of 188': int(sum(M['first'][q]['hit@3'] for q in s.answerable)), **{f'minus {t}': {m: L.minus('first', a, '188', m) for m in ('ndcg@10', 'hit@3')} for t, a in (('merged after', 'rrf-reordered+minilm'), ('not merged', 'reordered'))}}
out['merge first, then reorder']['nDCG@10, the 188'] = {t: L.r4(np.mean([M[k][q]['ndcg@10'] for q in s.answerable])) for t, k in (('merge, then reorder', 'first'), ('reorder, then merge', 'rrf-reordered+minilm'), ('reorder only', 'reordered'))}
out['rrf minus the model alone, the 300'] = {n: L.minus('rrf-' + n, n, '300', 'ndcg@10') for n in L.MODELS}
# the course's choice for wren, RRF with MiniLM at k = 60, against everything with a higher value (weighted fusion only on the 188: its weights come from the 320)
out['against RRF with MiniLM, k = 60'] = {st: {n: L.minus(n, 'rrf-minilm', st, 'ndcg@10') for n in ('k1-minilm', 'bge', 'qwen3', 'rrf-bge', 'rrf-qwen3', *(('w-minilm', 'w-bge', 'w-qwen3') if st == '188' else ()))} for st in ('188', '320')}
z = [len(R['bm25'][q]) for q in s.answerable]; out['BM25 lists of the 188'] = {'shorter than 1,000': sum(v < 1000 for v in z), 'shortest': min(z)}
# wren: which claims are gained and lost
G = lambda *p: json.load(open(W.path(*p)))['answers']; old, train, new = G('gen', 'wren.json'), G('gen', 'wren_train.json'), G('..', 'l7', 'wren_l7.json'); A = set(s.answerable)
V = {'bm25': {**{q: old[q]['bm25'] for q in s.test}, **{q: train[q]['bm25'] for q in L.new}}, 'rrf': {**{q: old[q]['rrf-minilm'] for q in s.test}, **{q: new[q]['rrf'] for q in L.new}}, 'weighted': {q: new[q]['weighted'] for q in L.ALL}}
ok = lambda k, q: W.verdict(V[k][q]['answer']) == s.label(q); hit = lambda k, q: len(set(V[k][q]['ids']) & set(s.rel[q])); out['wren'] = {'the 112': {k: sum(ok(k, q) for q in s.test if q not in A) for k in V}}; assert len(s.test) - len(A) == 112
for st in ('188', '320'):
    o = out['wren'][st] = {}
    for t in ('rrf', 'weighted'):
        for name, a, b in (('gained', 'bm25', t), ('lost', t, 'bm25')):
            C = [q for q in L.SETS[st] if ok(b, q) and not ok(a, q)]
            h = [(hit('bm25', q) > 0, hit(t, q) > 0) for q in C]
            o[f'{t}, {name}'] = {'claims': len(C), 'a marked abstract came into the first three': h.count((False, True)), 'left it': h.count((True, False)), 'there both times': h.count((True, True)), 'neither time': h.count((False, False)), 'there both times, number of marked ones changed': sum(hit('bm25', q) != hit(t, q) and hit('bm25', q) > 0 and hit(t, q) > 0 for q in C), 'there both times, same abstracts in another order': sum(set(V['bm25'][q]['ids']) == set(V[t][q]['ids']) for q in C), 'said Unable with BM25': sum(W.verdict(V['bm25'][q]['answer']) == 'NEI' for q in C)}
        C = L.SETS[st]; o[f'{t}, all'] = {'came in': sum(not hit('bm25', q) and hit(t, q) > 0 for q in C), 'left': sum(hit('bm25', q) > 0 and not hit(t, q) for q in C), 'right among those with a marked abstract': {k: [sum(ok(k, q) for q in C if hit(k, q)), sum(hit(k, q) > 0 for q in C)] for k in ('bm25', t)}}
C = [q for q in s.test if q not in A]; x = np.array([float(ok('rrf', q)) - float(ok('bm25', q)) for q in C]); D = L.draws(C); v = D @ x / D.sum(1)   # these claims do cite abstracts, only none that settles them: linked like the others
out['wren']['the 112, rrf minus bm25'] = {'won': int((x > 0).sum()), 'lost': int((x < 0).sum()), 'diff': L.r6(x.mean()), 'linked': [L.r6(np.percentile(v, 2.5)), L.r6(np.percentile(v, 97.5))]}
# why reordering first and merging afterwards costs: where the claims lose, which of the two lists has the marked abstract lower?
at = lambda n, q: min([i for i, d in enumerate(L.ids(R[n][q]), 1) if d in s.rel[q]] or [9999]); Q = s.answerable; nd = lambda n, q: M[n][q]['ndcg@10']; low = [q for q in Q if nd('rrf-reordered+minilm', q) < nd('reordered', q) - 1e-9]; up = [q for q in Q if nd('rrf-reordered+minilm', q) > nd('reordered', q) + 1e-9]
out['reorder, then merge, against the reordered list'] = {'lower': len(low), 'higher': len(up), 'lower, MiniLM has the marked abstract further down than the reordered list': sum(at('minilm', q) > at('reordered', q) for q in low), 'higher, MiniLM has it further down': sum(at('minilm', q) > at('reordered', q) for q in up), 'higher, MiniLM has it further up': sum(at('minilm', q) < at('reordered', q) for q in up)}
json.dump(out, open(f'{H}/review.json', 'w'), indent=1); print(json.dumps(out, indent=1))
