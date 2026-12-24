"""Claims and questions after each repair, through every search. CPU. Needs scifact, nfcorpus and draws answered (generate.py). Saves <BIG>/runs_<set>.json {search: {question kind: {id: [first 100 ids]}}} and out/scores_raw.json (per claim)."""
from common import *
import torch; torch.set_num_threads(4)
s, S = sets(); K = ('claim', 'rewrite', 'wordings', 'hyde alone', 'hyde + claim'); EMB = ('minilm', 'bge', 'qwen3')
lines = lambda t: [x for x in (re.sub(r'^\s*(?:\d+[.)]|[-*])\s*', '', l).strip().strip('"') for l in t.split('\n')) if len(x) > 8][:3]
def fused(ls): return [d for d, _ in W.rrf([l[:1000] for l in ls], depth=100)]            # each list 1,000 deep, as wren's own search (the world's rrf-minilm)
def go(name, C, ids, A):
    R = {n: {k: {} for k in K} for n in ('bm25',) + EMB + ('merged',)}; bm = W.BM25(C.texts); W3 = {i: lines(A['wordings|' + i]) for i in ids}; few = [i for i in ids if len(W3[i]) < 3]; print(name, len(ids), 'fewer than three wordings:', len(few))
    B = lambda t: [d for d, _ in bm.search(t, 1000)]; bl, dl = {}, {}
    for i in ids:
        q, h = C.claims[i], A['hyde|' + i]; bl[i] = [B(x) for x in [q] + W3[i]]; r = R['bm25']
        r['claim'][i] = bl[i][0]; r['rewrite'][i] = B(A['rewrite|' + i]); r['wordings'][i] = fused(bl[i]); r['hyde alone'][i] = B(h); r['hyde + claim'][i] = B(' '.join([q] * 5 + [h]))
    for m in EMB:
        did, X = W.vectors(name, m, 'docs'); p = W.prefix(m, name); vp = f'{BIG}/vec_{name}_{m}.npz'
        if not os.path.exists(vp):
            M = W.encoder(m); V = {}; V['claim'] = W.encode(M, [C.claims[i] for i in ids], p); V['rewrite'] = W.encode(M, [A['rewrite|' + i] for i in ids], p); V['hyde alone'] = W.encode(M, [A['hyde|' + i] for i in ids])      # the passage goes in as a passage: no prefix
            a = V['claim'] + V['hyde alone']; V['hyde + claim'] = a / np.linalg.norm(a, axis=1, keepdims=True); V['words'] = W.encode(M, [w for i in ids for w in W3[i]], p); np.savez(vp, **V)
        V = {k: v for k, v in np.load(vp).items()}
        top = lambda Q: [[d for d, _ in l] for l in W.search(Q, X, did, 1000)]
        for k in ('claim', 'rewrite', 'hyde alone', 'hyde + claim'): R[m][k] = dict(zip(ids, top(V[k])))
        f = [(i, w) for i in ids for w in W3[i]]; t = top(V['words']); ex = {i: [R[m]['claim'][i]] for i in ids}
        for (i, _), l in zip(f, t): ex[i].append(l)
        R[m]['wordings'] = {i: fused(ex[i]) for i in ids}
        if m == 'minilm': dl = ex
        print(name, m, 'done', flush=True)
    for k in K:
        for i in ids: R['merged'][k][i] = fused(bl[i] + dl[i]) if k == 'wordings' else fused([R['bm25'][k][i], R['minilm'][k][i]])
    old = {n: W.run(name, {'merged': 'rrf-minilm'}.get(n, n)) for n in R}; chk = [i for i in ids if i in old['bm25']]; print('claim lists equal to the world\'s, first ten:', {n: sum([d for d, _ in old[n][i][:10]] == R[n]['claim'][i][:10] for i in chk) for n in R}, 'of', len(chk))
    json.dump({n: {k: {i: l[:100] for i, l in v.items()} for k, v in r.items()} for n, r in R.items()}, open(f'{BIG}/runs_{name}.json', 'w'))
    return {n: {k: {i: {x: W.one(l, C.rel[i])[x] for x in ('ndcg@10', 'hit@3', 'recall@100')} for i, l in v.items()} for k, v in r.items()} for n, r in R.items()}
if __name__ == '__main__':
    raw = {'scifact': go('scifact', s, S['300'] + S['260'], answers('scifact'))}; n = W.nfcorpus(); raw['nfcorpus'] = go('nfcorpus', n, n.test, answers('nfcorpus')); json.dump(raw, open(BIG + '/scores_raw.json', 'w'))
    # eight drawn passages for each of the 300 claims, MiniLM: each alone with the claim, and the average of all
    D = answers('draws'); ids = S['300']; M = W.encoder('minilm'); did, X = W.vectors('scifact', 'minilm', 'docs'); q = np.load(BIG + '/vec_scifact_minilm.npz')['claim'][:300]; H = W.encode(M, [t for i in ids for t in D['hyde|' + i]]).reshape(300, 8, -1); out = {}
    unit = lambda a: a / np.linalg.norm(a, axis=1, keepdims=True)
    for k, V in [(f'draw {j + 1}', unit(q + H[:, j])) for j in range(8)] + [('all eight', unit(q + H.sum(1)))]: out[k] = {i: {x: W.one([d for d, _ in l], s.rel[i])[x] for x in ('ndcg@10', 'hit@3')} for i, l in zip(ids, W.search(V, X, did, 100))}
    json.dump(out, open(BIG + '/draws_raw.json', 'w')); print('done')
