"""The example of section 4: one two-part question, its lists, both merges. Writes out/two_part.json"""
from common import *
import torch; torch.set_num_threads(1)
R = json.load(open(BIG + '/hotpot_rows.json')); r = next(x for x in R if x['question'].startswith('Are Phlebodium and Pieris both')); _, T = W.hotpot(); ids = list(T); texts = {t: t + '. ' + x for t, x in T.items()}; bm = W.BM25(texts); M = W.encoder('minilm'); X = np.load(BIG + '/hotpot_minilm.npy')
f = lambda q: [d for d, _ in W.rrf([[d for d, _ in bm.search(q, 1000)], [d for d, _ in W.search(W.encode(M, [q]), X, ids, 1000)[0]]], depth=100)]
Q = [r['question']] + r['parts']; L = [f(q) for q in Q]; m = W.rrf(L[1:], depth=100)
out = {'question': Q[0], 'parts': r['parts'], 'needed': r['gold'], 'texts': {g: T[g] for g in r['gold']}, 'first six': [l[:6] for l in L], 'places of the needed': [[l.index(g) + 1 if g in l else None for g in r['gold']] for l in L], 'turns': r['turns'],
       'rrf': [[d, round(s, 5), [l.index(d) + 1 if d in l else None for l in L[1:]]] for d, s in m[:8]], 'rrf, the needed': [[d, i + 1, round(s, 5), [l.index(d) + 1 if d in l else None for l in L[1:]]] for i, (d, s) in enumerate(m) if d in r['gold']]}
rank = [d for d, _ in m]; both_l = lambda d: d in L[1] and d in L[2]  # added after the third review: which texts stand before the needed ones
out['before the needed'] = {g: {'in both lists': sum(map(both_l, rank[:rank.index(g)])), 'in one list': [[d, [l.index(d) + 1 if d in l else None for l in L[1:]]] for d in rank[:rank.index(g)] if not both_l(d)]} for g in r['gold']}
write('two_part', out); print(json.dumps(out, indent=0, ensure_ascii=False))
