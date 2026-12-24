"""Every number of lesson 8 (PLAN.md). CPU, a few minutes; needs the world's data ($RAGW) and score.py's and wren_answers.py's files ($RAGW/../l8).
  OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B measure.py     writes out.json
A part whose files are not there yet is left out, and named at the end."""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [H, f'{T}/src/world', f'{T}/src/lesson0']
import numpy as np, ragw as W, training_claims as TC
O = W.path('..', 'l8'); s = W.scifact(); f = W.nfcorpus(); new = TC.sets()[2]; out = {}; missing = []; r4 = lambda x: round(float(x), 4); r6 = lambda x: round(float(x), 6)
SETS = {'188': s.answerable, '300': s.test, '320': new, 'NFCorpus': f.test}; REL = {k: (f.rel if k == 'NFCorpus' else s.rel) for k in SETS}; KS = (1, 3, 5, 10, 20, 30, 50, 100); ids = lambda l: [d for d, _ in l]
# ---- first lists and scores
bm = W.BM25(s.texts); d_, X = W.vectors('scifact', 'minilm', 'docs'); qi, Q = W.vectors('scifact', 'minilm', 'claims'); at = {q: i for i, q in enumerate(qi)}
B = {**{q: ids(l) for q, l in W.run('scifact', 'bm25').items()}, **{q: ids(bm.search(s.claims[q], 1000)) for q in new}}
M = dict(zip(new, W.search(Q[[at[q] for q in new]], X, d_, 1000))); J = {**{q: ids(l) for q, l in W.run('scifact', 'rrf-minilm').items()}, **{q: ids(W.rrf([B[q], ids(M[q])])) for q in new}}
FIRST = {k: {'words': B, 'merged': J} for k in ('188', '300', '320')} | {'NFCorpus': {'words': {q: ids(l) for q, l in W.run('nfcorpus', 'bm25').items()}, 'merged': {q: ids(l) for q, l in W.run('nfcorpus', 'rrf-minilm').items()}}}
for q in f.test: FIRST['NFCorpus']['words'].setdefault(q, [])
SC = {'scifact': {'small': {}, 'large': {}}, 'nfcorpus': {'small': {}, 'large': {}}}
def load(p, st, m):
    if not os.path.exists(p): missing.append(p); return
    for q, d, x in json.load(open(p)): SC[st][m].setdefault(q, {})[d] = x
for m, n in (('small', 'ce-minilm'), ('large', 'qwen3-rr')): load(W.path('rerank', n + '.json'), 'scifact', m); load(f'{O}/new_{m}.json', 'scifact', m); load(f'{O}/food_{m}.json', 'nfcorpus', m)
st = lambda k: 'nfcorpus' if k == 'NFCorpus' else 'scifact'
have = lambda k, m: all(q in SC[st(k)][m] or not FIRST[k]['merged'].get(q) for q in SETS[k])
def rr(k, fl, m, q, K, S=None): l = FIRST[k][fl][q]; S = S or SC[st(k)][m][q]; return sorted(l[:K], key=lambda d: -S[d]) + l[K:]
one = lambda l, k, q: W.one(l, REL[k][q])
# ---- ranges: plain, and claims that share a marked abstract drawn together
def groups(k):
    up = {}
    def top(x):
        while up.setdefault(x, x) != x: x = up[x]
        return x
    for q in SETS[k]:
        for x in REL[k][q]: up[top(('d', x))] = top(('q', q))
    j = {}; return np.array([j.setdefault(top(('q', q)), len(j)) for q in SETS[k]])
def draws(k): j = groups(k); n = j.max() + 1; g = np.random.default_rng(0); return np.stack([np.bincount(g.integers(0, n, n), minlength=n)[j] for _ in range(10000)]).astype(float)
DR = {k: draws(k) for k in ('188', '300', '320')}
def rng(x, k):
    x = np.asarray(x, float); p = W.paired(np.zeros(len(x)), x); o = {'diff': r6(x.mean()), 'plain': [p['low'], p['high']], 'up': int((x > 1e-9).sum()), 'down': int((x < -1e-9).sum())}
    if k in DR: v = DR[k] @ x / DR[k].sum(1); o['linked'] = [r6(np.percentile(v, 2.5)), r6(np.percentile(v, 97.5))]
    return o
# ---- questions 1 and 2
MM = {}
for k in SETS:
    for fl in ('words', 'merged'):
        MM[k, fl, None, 0] = [one(FIRST[k][fl][q][:100], k, q) for q in SETS[k]]
        for m in ('small', 'large'):
            if have(k, m):
                for K in KS: MM[k, fl, m, K] = [one(rr(k, fl, m, q, K)[:100], k, q) for q in SETS[k]]
mean = lambda v: {**{x: r4(np.mean([r[x] for r in v])) for x in ('ndcg@10', 'recall@3', 'recall@10', 'mrr@10')}, 'first three': int(sum(r['hit@3'] for r in v))}
out['means'] = {}; [out['means'].setdefault(k, {}).setdefault(fl, {}).update({'as it was' if m is None else f'{m} {K}': mean(v)}) for (k, fl, m, K), v in MM.items()]
W0 = json.load(open(f'{W.HERE}/numbers.json')); assert abs(out['means']['300']['words']['large 100']['ndcg@10'] - .7715) < 6e-5 and abs(out['means']['300']['merged']['small 100']['ndcg@10'] - .6864) < 6e-5 and abs(out['means']['188']['words']['large 100']['ndcg@10'] - .893) < 6e-4
def minus(a, b, k, x): return rng([p[x] - q[x] for p, q in zip(MM[a], MM[b])], k)
XS = ('ndcg@10', 'hit@3'); out['against the first list, K = 100'] = {k: {f'{m} on {fl}': {x: minus((k, fl, m, 100), (k, fl, None, 0), k, x) for x in XS} for fl in ('words', 'merged') for m in ('small', 'large') if (k, fl, m, 100) in MM} for k in SETS}
out['K = 100 minus K = 20'] = {k: {f'{m} on {fl}': {x: minus((k, fl, m, 100), (k, fl, m, 20), k, x) for x in XS} for fl in ('words', 'merged') for m in ('small', 'large') if (k, fl, m, 100) in MM} for k in SETS}
# not planned, added when K = 10 turned out so good on the 188: 100 against 10
out['K = 100 minus K = 10 (not planned)'] = {k: {f'{m} on {fl}': {x: minus((k, fl, m, 100), (k, fl, m, 10), k, x) for x in XS} for fl in ('words', 'merged') for m in ('small', 'large') if (k, fl, m, 100) in MM} for k in SETS}
out['large minus small, K = 100'] = {k: {fl: {x: minus((k, fl, 'large', 100), (k, fl, 'small', 100), k, x) for x in XS} for fl in ('words', 'merged') if (k, fl, 'large', 100) in MM} for k in SETS}
out['large on merged minus large on words, K = 100'] = {k: {x: minus((k, 'merged', 'large', 100), (k, 'words', 'large', 100), k, x) for x in XS} for k in SETS if (k, 'merged', 'large', 100) in MM}
out['best K'] = {}
for fl in ('words', 'merged'):
    for m in ('small', 'large'):
        if ('320', fl, m, 100) not in MM: continue
        v = {K: np.mean([r['ndcg@10'] for r in MM['320', fl, m, K]]) for K in KS}; K = max(v, key=v.get); w = {K: np.mean([r['ndcg@10'] for r in MM['188', fl, m, K]]) for K in KS}
        out['best K'][f'{m} on {fl}'] = {'chosen on the 320': K, 'nDCG@10 on the 188 with it': r4(w[K]), 'best on the 188 (cheating)': max(w, key=w.get), 'chosen minus as it was, 188': minus(('188', fl, m, K), ('188', fl, None, 0), '188', 'ndcg@10')}
# recall@K: the ceiling
def rec(k, fl, K): return r4(np.mean([len(set(FIRST[k][fl][q][:K]) & set(REL[k][q])) / len(REL[k][q]) for q in SETS[k]]))
out['recall@K'] = {k: {fl: {K: rec(k, fl, K) for K in KS + ((200, 500, 1000) if fl == 'words' and k != 'NFCorpus' else ())} for fl in ('words', 'merged')} for k in SETS}
out['a marked abstract in the first K, of the 188'] = {fl: {K: sum(bool(set(FIRST['188'][fl][q][:K]) & set(s.rel[q])) for q in s.answerable) for K in KS} for fl in ('words', 'merged')}
b = '1379'; D = lambda n: sum(1 / math.log2(i + 1) for i in range(1, n + 1)); pl = [i for i, d in enumerate(B[b], 1) if d in s.rel[b]]; assert pl == [3, 5, 11, 36]
out['birth weight, places in BM25'] = pl; out['birth weight, ceiling'] = {K: {'marked in the first K': sum(p <= K for p in pl), 'best nDCG@10': r4(D(sum(p <= K for p in pl)) / D(4)), **({f'{m} reranker reaches': r4(one(rr('188', 'words', m, b, K), '188', b)['ndcg@10']) for m in ('small', 'large')}), **{f'{m}: places of the marked ones': [i for i, d in enumerate(rr('188', 'words', m, b, K), 1) if d in s.rel[b]] for m in ('small', 'large')}} for K in (3, 5, 10, 20, 50, 100)}
# the small reranker over the whole library (the deeper lists of the first plan were dropped, see PLAN.md)
if os.path.exists(f'{O}/all_small.npz'):
    z = np.load(f'{O}/all_small.npz'); I = list(z['ids']); R = [one([I[j] for j in np.argsort(-v, kind='stable')[:100]], '188', q) for q, v in zip(z['claims'], z['scores'])]; assert list(z['claims']) == s.answerable; out['whole library, small'] = {**mean(R), 'minus K = 100 on words': {x: rng([p[x] - q[x] for p, q in zip(R, MM['188', 'words', 'small', 100])], '188') for x in XS}, 'minus merged as it was': {x: rng([p[x] - q[x] for p, q in zip(R, MM['188', 'merged', None, 0])], '188') for x in XS}, 'minus merged, K = 10': {x: rng([p[x] - q[x] for p, q in zip(R, MM['188', 'merged', 'small', 10])], '188') for x in XS}}
else: missing.append('all')
# ---- question 5: what the score means
sig = lambda x: 1 / (1 + math.exp(-x)); out['score as a probability'] = {}
for k in ('188', '320'):
    for m in ('small', 'large'):
        if not have(k, m): continue
        P = [(sig(SC['scifact'][m][q][d]), d in s.rel[q]) for q in SETS[k] for d in B[q][:100]]; bins = [(0, .1), (.1, .5), (.5, .9), (.9, .99), (.99, 1.0001)]
        out['score as a probability'][f'{k} {m}'] = {'pairs': len(P), 'marked': sum(y for _, y in P), **{f'{a} to {min(b, 1)}': {'pairs': len(v), 'marked': sum(v), 'share': r4(np.mean(v)) if v else None} for a, b in bins for v in [[y for p, y in P if a <= p < b]]}, 'above 0.9': {'pairs': len(v9), 'marked': sum(v9), 'share': r4(np.mean(v9))} if (v9 := [y for p, y in P if p > .9]) else None}
out['nothing found'] = {}
for m in ('small', 'large', 'BM25'):
    if m != 'BM25' and not have('320', m): continue
    def tops(k):
        a, e = [], []
        for q in SETS[k]:
            S = dict(bm.search(s.claims[q], 101)) if m == 'BM25' else SC['scifact'][m][q]; l = B[q][:100]; mk = [d for d in l if d in s.rel[q]]
            if mk: a.append(max(S[d] for d in l)); e.append(max([S[d] for d in l if d not in s.rel[q]] or [-99]))
        return np.array(a), np.array(e)
    a, e = tops('320'); t = float(np.quantile(a, .1)); a2, e2 = tops('188'); auc = lambda a, e: r4(np.mean((a[:, None] > e[None]) + .5 * (a[:, None] == e[None])))
    out['nothing found'][m] = {'lists with a marked abstract, 320 and 188': [len(a), len(a2)], 'threshold chosen on the 320': r4(t), 'as a probability': r4(sig(t)) if m != 'BM25' else None, '320: passed with, refused without': [r4((a >= t).mean()), r4((e < t).mean())], '188: passed with, refused without': [int((a2 >= t).sum()), int((e2 < t).sum())], 'AUROC on the 188': auc(a2, e2), 'at 0.5: passed with, refused without, 188': [int((a2 >= 0).sum()), int((e2 < 0).sum())] if m != 'BM25' else None}
    out['nothing found'][m]['tops'] = {'with': sorted(r4(v) for v in a2), 'without': sorted(r4(v) for v in e2)}
# ---- question 6: wren
G = lambda *p: json.load(open(W.path(*p)))
if os.path.exists(f'{O}/wren_why.json'):
    w = G('..', 'l8', 'wren_why.json'); A = w['answers']; old = G('gen', 'wren.json')['answers']; ro = G('..', 'l2', 'wren_reordered.json')['answers']; tr = G('gen', 'wren_train.json')['answers']; te = set(s.test); V = {}
    for q, v in w['four'].items():
        for c, i in v.items():
            if q in te and c == 'BB': x = old[q]['bm25']; assert x['ids'] == i
            elif q in te and c == 'RR': x = ro[q]['reordered']; assert x['ids'] == i
            elif c == 'BB': x = tr[q]['bm25']; assert x['ids'] == i
            elif q in te and i == v['BB']: x = old[q]['bm25']
            elif q in te and i == v['RR']: x = ro[q]['reordered']
            else: x = A['|'.join((q, *i))]
            V[q, c] = W.verdict(x['answer'])
    ok = lambda q, c: float(V[q, c] == s.label(q)); hit = lambda q, c: bool(set(w['four'][q][c]) & set(s.rel[q])); res = out['wren'] = {}
    rep = [q for q in new if '|'.join((q, *w['four'][q]['BB'])) in A]; res['BM25 three answered again on the 320: asked, verdicts that differ'] = [len(rep), sum(W.verdict(A['|'.join((q, *w['four'][q]['BB']))]['answer']) != V[q, 'BB'] for q in rep)]
    for k in ('188', '300', '320'):
        C = SETS[k]; g = lambda h: rng([h(q) for q in C], k); res[k] = {'right': {c: int(sum(ok(q, c) for q in C)) for c in ('BB', 'BR', 'RB', 'RR')}, 'marked abstract in the three': {c: sum(hit(q, c) for q in C) for c in ('BB', 'RR')},
            '(a) reranker as it is minus BM25 as it is': g(lambda q: ok(q, 'RR') - ok(q, 'BB')), '(b) order': g(lambda q: (ok(q, 'BR') + ok(q, 'RR') - ok(q, 'BB') - ok(q, 'RB')) / 2), '(c) which three': g(lambda q: (ok(q, 'RB') + ok(q, 'RR') - ok(q, 'BB') - ok(q, 'BR')) / 2),
            'supported, contradicted, right': {c: [int(sum(ok(q, c) for q in C if s.label(q) == l)) for l in ('SUPPORT', 'CONTRADICT')] for c in ('BB', 'RR')}, 'unable': {c: sum(V[q, c] == 'NEI' for q in C) for c in ('BB', 'BR', 'RB', 'RR')}}
        z = [hit(q, 'BB') and hit(q, 'RR') for q in C]; h = lambda q: (ok(q, 'RB') + ok(q, 'RR') - ok(q, 'BB') - ok(q, 'BR')) / 2
        def sub(sel):
            i = np.array([j for j, v in enumerate(sel) if v]); x = np.array([h(C[j]) for j in i]); D = DR[k][:, i]; v = D @ x / D.sum(1); y = np.array([ok(C[j], 'RR') - ok(C[j], 'BB') for j in i]); u = D @ y / D.sum(1); return {'claims': len(i), 'right BB, RR': [int(sum(ok(C[j], c) for j in i)) for c in ('BB', 'RR')], '(c)': [r4(x.mean()), r4(np.percentile(v, 2.5)), r4(np.percentile(v, 97.5))], '(a)': [r4(y.mean()), r4(np.percentile(u, 2.5)), r4(np.percentile(u, 97.5))]}
        res[k]['a marked abstract in both threes'] = sub(z); res[k]['in the reranker\'s only'] = sum(hit(q, 'RR') and not hit(q, 'BB') for q in C); res[k]['in BM25\'s only'] = sum(hit(q, 'BB') and not hit(q, 'RR') for q in C)
        for t, x, y in (('gained', 'RR', 'BB'), ('lost', 'BB', 'RR')): L = [q for q in C if ok(q, x) and not ok(q, y)]; res[k][t] = {'claims': len(L), 'marked: only reranker, only BM25, both, neither': [sum(hit(q, 'RR') and not hit(q, 'BB') for q in L), sum(hit(q, 'BB') and not hit(q, 'RR') for q in L), sum(hit(q, 'RR') and hit(q, 'BB') for q in L), sum(not hit(q, 'RR') and not hit(q, 'BB') for q in L)]}
else: missing.append('wren_why')
# ---- question 7: an ordinary model as reranker
if os.path.exists(f'{O}/llm_rerank.json') and 'steps' in (z := G('..', 'l8', 'llm_rerank.json')):
    C = s.answerable; pt = [one(sorted(B[q][:20], key=lambda d: -z['point'][q][d]) + B[q][20:100], '188', q) for q in C]; ls = [one(z['list'][q] + B[q][20:100], '188', q) for q in C]; base = MM['188', 'words', None, 0]; x = {'BM25': base, 'point by point': pt, 'by list': ls, 'small': MM['188', 'words', 'small', 20], 'large': MM['188', 'words', 'large', 20]}
    out['wren as reranker, K = 20'] = {'means': {n: mean(v) for n, v in x.items()}, 'minus BM25': {n: rng([p['ndcg@10'] - q['ndcg@10'] for p, q in zip(v, base)], '188') for n, v in x.items() if n != 'BM25'}, 'large minus': {n: rng([p['ndcg@10'] - q['ndcg@10'] for p, q in zip(x['large'], v)], '188') for n, v in x.items() if n != 'large'}, 'list minus point': rng([p['ndcg@10'] - q['ndcg@10'] for p, q in zip(ls, pt)], '188'), 'calls, faulty, left out': [z['calls'], z['faulty'], z['left out']], 'first choice is yes or no': z['point: first choice is yes or no'], 'examples': {q: {'places of the marked one after each call': [next((i for i, d in enumerate(l, 1) if d in s.rel[q]), None) for l in z['steps'][q]], 'calls': z['example calls'].get(q)} for q in ('1024', '1088')}}
    # the claim drawn on the page: the first, by number, with one marked abstract that BM25 has at places 11 to 20 and the list way brings into the first three
    at = lambda l, q: [i for i, d in enumerate(l, 1) if d in s.rel[q]]; ex = [q for q in sorted(C, key=int) if len(s.rel[q]) == 1 and at(B[q][:20], q) and at(B[q][:20], q)[0] > 10]; got = [q for q in ex if at(z['list'][q], q)[0] < 4]
    out['window example'] = {'claims with it at 11 to 20': len(ex), 'of these in the first three after': len(got), 'claim': got[0] if got else None, 'places after each step': {q: [at(l, q)[0] for l in z['steps'][q]] for q in ex}}
    if got: q = got[0]; json.dump({'claim': s.claims[q], 'id': q, 'orders': z['steps'][q], 'marked': list(s.rel[q]), 'titles': {d: s.docs[d]['title'] for d in z['steps'][q][0]}}, open(f'{H}/window.json', 'w'), indent=1, ensure_ascii=False)
else: missing.append('llm_rerank')
# ---- question 9: asked by the review, not planned (PLAN.md)
D300 = DR['300']; pos = {q: i for i, q in enumerate(s.test)}
def part(C, x):
    """A part of the 300: mean, linked range with the 300's draws, plain range."""
    x = np.asarray(x, float); D = D300[:, [pos[q] for q in C]]; v = D @ x / D.sum(1); p = W.paired(np.zeros(len(x)), x); return {'claims': len(C), 'diff': r6(x.mean()), 'linked': [r6(np.percentile(v, 2.5)), r6(np.percentile(v, 97.5))], 'plain': [p['low'], p['high']], 'up': int((x > 1e-9).sum()), 'down': int((x < -1e-9).sum())}
nd = {q: b['ndcg@10'] - a['ndcg@10'] for q, a, b in zip(s.test, MM['300', 'merged', None, 0], MM['300', 'merged', 'small', 100])}; rest = [q for q in s.test if q not in set(s.answerable)]
from transformers import AutoTokenizer
tk = AutoTokenizer.from_pretrained(W.snapshot(**W.RERANKERS['ce-minilm'])); cut = {q: any(len(tk(s.claims[q], s.texts[d])['input_ids']) > 512 for d in s.rel[q]) for q in s.test}
out['small on merged minus as it was, the 300 in parts (not planned)'] = {n: part(C, [nd[q] for q in C]) for n, C in (('the 188', s.answerable), ('the 112', rest), ('marked abstract cut at 512', [q for q in s.test if cut[q]]), ('marked abstract whole', [q for q in s.test if not cut[q]]))}
out['against the merged list, other K (not planned)'] = {k: {f'{m} {K}': {x: minus((k, 'merged', m, K), (k, 'merged', None, 0), k, x) for x in XS} for m in ('small', 'large') for K in (10, 20, 30, 50, 100)} for k in SETS}
if 'wren' in out:
    out['wren']['112 (not planned)'] = {'claims': len(rest), 'right': {c: int(sum(ok(q, c) for q in rest)) for c in ('BB', 'BR', 'RB', 'RR')}, '(b) order': part(rest, [(ok(q, 'BR') + ok(q, 'RR') - ok(q, 'BB') - ok(q, 'RB')) / 2 for q in rest]), '(c) which three': part(rest, [(ok(q, 'RB') + ok(q, 'RR') - ok(q, 'BB') - ok(q, 'BR')) / 2 for q in rest])}
# ---- question 8: wren with the merged list as it was, and reranked
if os.path.exists(f'{O}/wren_merged.json'):
    w = G('..', 'l8', 'wren_merged.json'); assert w['done'] == w['of']; v = lambda q, c: W.verdict(w['as it was'][q] if w['three'][q][c] == w['three'][q]['as'] else w['answers']['|'.join((q, *w['three'][q][c]))]['answer'])
    VM = {(q, c): v(q, c) for q in w['three'] for c in ('as', '10', '100')}; okm = lambda q, c: float(VM[q, c] == s.label(q)); assert all(w['three'][q][str(K)] == rr('300', 'merged', 'large', q, K)[:3] for q in s.test for K in (10, 100)); res = out['wren, merged list'] = {}
    for k, C in (('300', s.test), ('188', s.answerable), ('112', rest), ('320', new)):
        g = (lambda x: part(C, x)) if k == '112' else (lambda x: rng(x, k)); res[k] = {'right': {c: int(sum(okm(q, c) for q in C)) for c in ('as', '10', '100')}, 'unable': {c: sum(VM[q, c] == 'NEI' for q in C) for c in ('as', '10', '100')}, 'the same three in the same order': {c: sum(w['three'][q][c] == w['three'][q]['as'] for q in C) for c in ('10', '100')}, **{f'{a} minus {b}': g([okm(q, a) - okm(q, b) for q in C]) for a, b in (('10', 'as'), ('100', 'as'), ('100', '10'))}, "10 minus BM25's three": g([okm(q, '10') - ok(q, 'BB') for q in C])}
else: missing.append('wren_merged')
json.dump(out, open(f'{H}/out.json', 'w'), indent=1); print('wrote out.json; missing:', missing)
