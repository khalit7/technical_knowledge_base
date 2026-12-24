"""Looked at after the first review, none of it planned (PLAN.md, last part). CPU, two minutes; needs enc.py's files, the world's and lesson 8's reranker scores, and $RAGW/../l9/runs.json.
  OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B extra.py      writes extra.json
1. the sparse model for abstracts only with every added word struck out, in all abstracts;  2. both measures on the same claims, for ColBERT-small and the small reranker over BM25's 100;
3. ColBERT-small over the merged list of lesson 7, beside the large reranker of lesson 8;  4. what a second step does to a first search;  5. how many texts each model cuts."""
import json, os, numpy as np, scipy.sparse as sp, enc, ragw as W
s, f = W.scifact(), W.nfcorpus(); NEW = enc.TC.sets()[2]; ALL = s.test + NEW; SETS = {'188': s.answerable, '300': s.test, '112': [q for q in s.test if q not in set(s.answerable)], '320': NEW, 'food': f.test}
D = {'scifact': s, 'nfcorpus': f}; QS = {'scifact': ALL, 'nfcorpus': f.test}; st = lambda k: 'nfcorpus' if k == 'food' else 'scifact'; L9 = os.path.expanduser('~/kb_data/rag/l9'); L8 = os.path.expanduser('~/kb_data/rag/l8'); r4 = lambda x: round(float(x), 4); r6 = lambda x: round(float(x), 6); out = {}
runs = json.load(open(f'{L9}/runs.json')); R = {n: {x: {q: [d for d, _ in l] for q, l in runs[n][x].items()} for x in runs[n]} for n in ('bm25', 'bge', 'small', 'splade-doc', 'bm25, then small', 'bm25, then small reranker', 'bge, then small reranker')}
# 1. added words struck out
m = enc.load('splade-doc'); tok = m.tokenizer; R['splade-doc, own words'] = {}
for x in D:
    X = sp.load_npz(f'{enc.OUT}/{x}_splade-doc_docs.npz').tocsr(); Q = sp.load_npz(f'{enc.OUT}/{x}_splade-doc_claims.npz').tocsr(); di = json.load(open(f'{enc.OUT}/{x}_docs_ids.json')); qi = json.load(open(f'{enc.OUT}/{x}_claims_ids.json')); r, c = [], []
    for i, z in enumerate(tok([D[x].texts[d] for d in di], truncation=True, max_length=512)['input_ids']): u = sorted(set(z)); r += [i] * len(u); c += u
    own = X.multiply(sp.csr_matrix((np.ones(len(r), np.float32), (r, c)), shape=X.shape)).tocsr(); S = (Q @ own.T).toarray(); R['splade-doc, own words'][x] = {q: [di[j] for j in np.argsort(-S[i], kind='stable')[:100]] for i, q in enumerate(qi)}
    if x == 'scifact': i, j = qi.index('1379'), di.index('27123743'); full = np.asarray((Q[i] @ X.T).todense())[0]; out['birth weight abstract, place'] = {'all weights': int((full > full[j]).sum()) + 1, 'added words struck out': int((S[i] > S[i][j]).sum()) + 1, 'score without added words': r4(S[i][j]), 'pieces of birthweight': tok.tokenize('birthweight')}
w = dict(m.decode(m.encode_document('The drug was given to newborns.'))); out['a sentence about newborns, its weight for ##rin'] = r4(w['##rin']); q = m.decode(m.encode_query('Which medication is safe for babies?')); out['section 6 by hand, rounded factors'] = r4(sum(round(float(v), 2) * round(float(w.get(x, 0)), 2) for x, v in q)); out['section 6, not rounded'] = r4(sum(float(v) * float(w.get(x, 0)) for x, v in q))
# 3. the merged list, reordered
bm = {'scifact': R['bm25']['scifact'], 'nfcorpus': {q: [d for d, _ in l] for q, l in W.run('nfcorpus', 'bm25').items()}}; d_, V = W.vectors('scifact', 'minilm', 'docs'); qi, Q = W.vectors('scifact', 'minilm', 'claims'); at = {q: i for i, q in enumerate(qi)}; B = W.BM25(s.texts); near = dict(zip(NEW, W.search(Q[[at[q] for q in NEW]], V, d_, 1000)))
J = {'scifact': {**{q: [d for d, _ in l] for q, l in W.run('scifact', 'rrf-minilm').items()}, **{q: [d for d, _ in W.rrf([[d for d, _ in B.search(s.claims[q], 1000)], [d for d, _ in near[q]]])] for q in NEW}}, 'nfcorpus': {q: [d for d, _ in l] for q, l in W.run('nfcorpus', 'rrf-minilm').items()}}
R['merged'] = {x: {q: J[x].get(q, [])[:100] for q in QS[x]} for x in D}; out['opening claims in the merged list'] = {c: J['scifact'][c].index(d) + 1 for c, d in (('1379', '27123743'), ('1024', '5373138'))}
SC = {}
for n, w in (('small', 'ce-minilm'), ('large', 'qwen3-rr')):
    SC[n] = {'scifact': {}, 'nfcorpus': {}}
    for p, x in ((W.path('rerank', w + '.json'), 'scifact'), (f'{L8}/new_{n}.json', 'scifact'), (f'{L8}/food_{n}.json', 'nfcorpus')):
        for q, d, v in json.load(open(p)): SC[n][x].setdefault(q, {})[d] = v
SC['colbert'] = {x: {} for x in D}
for x in D:
    z = np.load(f'{enc.OUT}/{x}_small_docs.npz'); v, a = z['vectors'].astype(np.float32), z['start']; z = np.load(f'{enc.OUT}/{x}_small_claims.npz'); u, b = z['vectors'].astype(np.float32), z['start']; di = {d: i for i, d in enumerate(json.load(open(f'{enc.OUT}/{x}_docs_ids.json')))}
    for i, q in enumerate(QS[x]): SC['colbert'][x][q] = {d: float((u[b[i]:b[i + 1]] @ v[a[di[d]]:a[di[d] + 1]].T).max(1).sum()) for d in R['merged'][x][q]}
for n in SC:
    for K in (10, 100): R[f'merged, then {n} {K}'] = {x: {q: sorted(l[:K], key=lambda d: -SC[n][x][q][d]) + l[K:] for q, l in R['merged'][x].items()} for x in D}
M = {n: {k: [W.one(R[n][st(k)][q], D[st(k)].rel[q]) for q in SETS[k]] for k in SETS} for n in R}; val = lambda n, k, m: np.array([v[m] for v in M[n][k]])
out['means'] = {k: {n: {'ndcg@10': r4(val(n, k, 'ndcg@10').mean()), 'first three': int(val(n, k, 'hit@3').sum()), 'claims': len(SETS[k])} for n in R} for k in SETS}
def groups(qs):
    up = {}
    def top(x):
        while up.setdefault(x, x) != x: x = up[x]
        return x
    for q in qs:
        for x in s.rel[q]: up[top(('d', x))] = top(('q', q))
    j = {}; return np.array([j.setdefault(top(('q', q)), len(j)) for q in qs])
def draws(qs): j = groups(qs); k = j.max() + 1; g = np.random.default_rng(0); return np.stack([np.bincount(g.integers(0, k, k), minlength=k)[j] for _ in range(10000)]).astype(float)
DR = {k: draws(SETS[k]) for k in ('188', '300', '112', '320')}
def minus(b, a, k, m):
    x = val(b, k, m) - val(a, k, m); p = W.paired(np.zeros(len(x)), x); o = {'diff': r6(x.mean()), 'plain': [p['low'], p['high']]}
    if k in DR: v = DR[k] @ x / DR[k].sum(1); o['linked'] = [r6(np.percentile(v, 2.5)), r6(np.percentile(v, 97.5))]
    return o
P = [('splade-doc', 'splade-doc, own words'), ('splade-doc, own words', 'bm25'), ('small', 'bm25'), ('bm25, then small', 'bm25, then small reranker'), ('merged, then small 100', 'merged'), ('merged, then small 10', 'merged'), ('merged, then colbert 10', 'merged'), ('merged, then colbert 100', 'merged'), ('merged, then colbert 10', 'merged, then large 10'), ('merged, then colbert 100', 'merged, then large 10'), ('merged, then large 10', 'merged'), ('small', 'merged'), ('bge, then small reranker', 'bge')]
out['paired'] = {k: {f'{b} minus {a}': {m: minus(b, a, k, m) for m in ('ndcg@10', 'hit@3')} for b, a in P} for k in SETS}
# 5. who cuts how many of SciFact's abstracts
from transformers import AutoTokenizer
n = np.array([len(z) for z in tok(list(s.texts.values()))['input_ids']]); out['abstracts longer than the limit'] = {'ColBERT, 300 with its mark': int((n + 1 > 300).sum()), 'MiniLM, 256': int((n > 256).sum()), 'bge-small and the sparse models, 512': int((n > 512).sum())}
json.dump(out, open(f'{enc.H}/extra.json', 'w'), indent=1); print(json.dumps({k: v for k, v in out.items() if k != 'paired'}, indent=0))
for k in SETS:
    for n, v in out['paired'][k].items(): print(k, n, {m: (x['diff'], x.get('linked') or x['plain']) for m, x in v.items()})
