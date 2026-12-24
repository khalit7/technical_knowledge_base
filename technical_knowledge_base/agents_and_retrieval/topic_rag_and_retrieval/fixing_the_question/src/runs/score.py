"""The numbers of sections 1 and 7 of PLAN.md, from the saved lists. CPU. Writes out/score.json"""
from common import *
s, S = sets(); raw = json.load(open(BIG + '/scores_raw.json')); K = ('rewrite', 'wordings', 'hyde alone', 'hyde + claim'); N = ('bm25', 'minilm', 'bge', 'qwen3', 'merged'); G = {g: groups(s, S[g]) for g in ('188', '300', '260')}; out = {'means': {}, 'diff': {}}
def vec(r, ids, x): return np.array([r[i][x] for i in ids])
def table(R, where, ids, g, names, kinds):
    m = out['means'].setdefault(where, {}); d = out['diff'].setdefault(where, {})
    for n in names:
        for k in ('claim',) + kinds: m[f'{n}: {k}'] = {'ndcg@10': round(float(vec(R[n][k], ids, 'ndcg@10').mean()), 4), 'first three': int(vec(R[n][k], ids, 'hit@3').sum()), 'recall@100': round(float(vec(R[n][k], ids, 'recall@100').mean()), 4)}
        for k in kinds:
            a, b = (vec(R[n][x], ids, 'ndcg@10') for x in ('claim', k)); u, v = (vec(R[n][x], ids, 'hit@3') for x in ('claim', k))
            d[f'{n}: {k}'] = {'ndcg@10': both(b - a, g), 'first three per 100': both(v - u, g, 100, 1), 'won lost': [int((v > u).sum()), int((v < u).sum())], 'better worse': [int((b > a).sum()), int((b < a).sum())]}
for g in ('188', '300', '260'): table(raw['scifact'], g, S[g], G[g], N, K)
nf = W.nfcorpus(); table(raw['nfcorpus'], 'nfcorpus', nf.test, list(range(len(nf.test))), N, K)
# after the reranker
if os.path.exists(BIG + '/rerank_both.json'):
    R = json.load(open(BIG + '/runs_scifact.json')); sc = {w: {} for w in ('claim', 'both')}
    for w in sc:
        for i, d, x in json.load(open(f'{BIG}/rerank_{w}.json')): sc[w].setdefault(i, {})[d] = x
    def again(n, k, i, w): l = sorted(R[n][k][i][:100], key=lambda d: -sc[w][i][d]); return {x: W.one(l, s.rel[i])[x] for x in ('ndcg@10', 'hit@3', 'recall@100')}
    # section 1b: as wren's search since lesson 8, only the first ten of the merged list reranked
    def ten(k, i): l = R['merged'][k][i]; l = sorted(l[:10], key=lambda d: -sc['claim'][i][d]) + l[10:]; return {x: W.one(l, s.rel[i])[x] for x in ('ndcg@10', 'hit@3', 'recall@100')}
    for g in ('188', '260', '300'): table({'merged': {k: {i: ten(k, i) for i in S[g]} for k in ('claim', 'hyde + claim', 'wordings', 'rewrite')}}, g + ', ten reranked', S[g], G[g], ('merged',), ('hyde + claim', 'wordings', 'rewrite'))
    for g, names in (('188', N), ('300', N), ('260', ('bm25', 'merged'))):
        Z = {n: {k: {i: again(n, k, i, 'claim') for i in S[g]} for k in ('claim', 'hyde + claim', 'wordings', 'rewrite')} for n in names}
        table(Z, g + ', reranked', S[g], G[g], names, ('hyde + claim', 'wordings', 'rewrite'))
        Y = {n: {'claim': Z[n]['claim'], 'it reads claim and passage': {i: again(n, 'claim', i, 'both') for i in S[g]}} for n in ('bm25', 'merged')}; table(Y, g + ', reranker reads both', S[g], G[g], ('bm25', 'merged'), ('it reads claim and passage',))
D = json.load(open(BIG + '/draws_raw.json')); a = {g: vec(raw['scifact']['minilm']['claim'], S[g], 'ndcg@10') for g in ('188',)}; out['draws, minilm, 188'] = {k: {'ndcg@10': round(float(vec(v, S['188'], 'ndcg@10').mean()), 4), 'first three': int(vec(v, S['188'], 'hit@3').sum()), 'minus claim': both(vec(v, S['188'], 'ndcg@10') - a['188'], G['188'])} for k, v in D.items()}
d8 = vec(D['all eight'], S['188'], 'ndcg@10') - np.mean([vec(D[f'draw {j}'], S['188'], 'ndcg@10') for j in range(1, 9)], 0); out['draws, minilm, 188']['all eight minus one drawn'] = both(d8, G['188'])
if os.path.exists(BIG + '/wren.json'):
    A = json.load(open(BIG + '/wren.json')); w = json.load(open(W.path('gen', 'wren.json')))['answers']; ok = lambda k: {i: W.verdict(A[k][i]['answer']) == s.label(i) for i in S['300']}; Y = {k: ok(k) for k in A}; nei = [i for i in S['300'] if i not in set(S['188'])]; o = out['wren'] = {'the world, claim, of 188': sum(W.verdict(w[i]['rrf-minilm']['answer']) == s.label(i) for i in S['188'])}
    for k in A: o[k] = {'of 188': sum(Y[k][i] for i in S['188']), 'of 112': sum(Y[k][i] for i in nei), 'supported, of 124': sum(Y[k][i] for i in S['188'] if s.label(i) == 'SUPPORT'), 'contradicted, of 64': sum(Y[k][i] for i in S['188'] if s.label(i) == 'CONTRADICT')}
    for k in A:
        if k != 'claim':
            for g in ('188', '300'): d = np.array([Y[k][i] - Y['claim'][i] for i in S[g]], float); o[f'{k} minus claim, {g}, per 100'] = both(d, G[g], 100, 1) | {'won lost': [int((d > 0).sum()), int((d < 0).sum())]}
T = {}
for k in ('follow', 'rewrite', 'wordings', 'hyde'):
    p = f'{BIG}/{k}_time.seconds.json'
    if os.path.exists(p): r = json.load(open(p)); T[k] = {'middle, s': round(float(np.median([x['seconds'] for x in r])), 3), 'slowest, s': round(max(x['seconds'] for x in r), 3), 'written, middle': int(np.median([x['written'] for x in r])), 'read, middle': int(np.median([x['read'] for x in r])), 'requests': len(r)}
out['time'] = T; c = json.load(open(BIG + '/scifact.cost.json')); out['cost of all'] = c; write('score', out)
