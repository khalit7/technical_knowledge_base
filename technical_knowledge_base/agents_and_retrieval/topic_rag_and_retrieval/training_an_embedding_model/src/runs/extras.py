"""Numbers of sections 6 and 7 that need no training: how hard a line-up of each size is for MiniLM as it was; the batch of four with one more column per claim; a mined abstract that is right. From the world's saved vectors. CPU, seconds. Writes extras.json."""
import json, random, numpy as np
from data import W, H, BIG, split
s, clean, train, held, why = split(); ids, X = W.vectors('scifact', 'minilm', 'docs'); qi, Q = W.vectors('scifact', 'minilm', 'claims'); at = {d: i for i, d in enumerate(ids)}; row = {q: i for i, q in enumerate(qi)}; r = lambda v, d=4: round(float(v), d); L = lambda n: json.load(open(f'{BIG}/{n}.json')); o = {}
cs = lambda q, d: float(Q[row[q]] @ X[at[d]]); sm = lambda v: np.exp(np.array(v) / .05 - max(v) / .05) / np.exp(np.array(v) / .05 - max(v) / .05).sum()
rng = random.Random(0); o['line-up'] = {}
for B in (2, 4, 8, 16, 32, 64, 128, 256):
    ok, loss, n = 0, [], 0
    for _ in range(max(8, 4000 // B)):
        b = rng.sample(train, B); c = [rng.choice(list(s.rel[q])) for q in b]
        for i, q in enumerate(b):
            v = [cs(q, d) if j == i or d not in s.rel[q] else -9 for j, d in enumerate(c)]; ok += v[i] >= max(v); loss.append(-np.log(sm(v)[i])); n += 1
    o['line-up'][B] = {'rows': n, 'the marked abstract is first': r(ok / n), 'mean loss': r(np.mean(loss))}
clash = lambda B: np.mean([(lambda b, c: any(j != i and c[j] in s.rel[q] for i, q in enumerate(b) for j in range(B)))(b := rng.sample(train, B), [rng.choice(list(s.rel[q])) for q in b]) for _ in range(4000)]); o['share of random batches with a clash'] = {B: r(clash(B), 3) for B in (4, 8, 32, 128)}
o['abstracts marked for more than one of the 400 claims'] = sum(v > 1 for v in __import__('collections').Counter(d for q in train for d in s.rel[q]).values())
B = {'kidney': '1148', 'drugs': '764', 'alcohol': '1268', 'desmond': '1156'}; D = [list(s.rel[q])[0] for q in B.values()]; cl = L('cleaned'); hard = {n: next(d for d in cl[q] if d not in D) for n, q in B.items()}; hard['desmond'] = next(d for d in cl['1156'] if s.docs[d]['title'].startswith('Adjustable gastric banding')); T = [[cs(q, d) for d in D + list(hard.values())] for q in B.values()]
o['with one more column each'] = {'hard': {n: {'abstract': d, 'title': s.docs[d]['title'], 'text': s.docs[d]['text'][:900]} for n, d in hard.items()}, 'table': [[r(v) for v in t] for t in T], 'shares': [[r(v) for v in sm(t)] for t in T], 'loss of each row': [r(-np.log(sm(t)[i])) for i, t in enumerate(T)], 'mean loss, 4 columns': r(np.mean([-np.log(sm(t[:4])[i]) for i, t in enumerate(T)])), 'mean loss, 8 columns': r(np.mean([-np.log(sm(t)[i]) for i, t in enumerate(T)]))}
q = '646'; w = L('mined')['self'][q][0]; m = list(s.rel[q])[0]; ch = L('chance')[q]; o['a wrong wrong answer'] = {'claim': q, 'text': s.claims[q], 'marked': [m, s.docs[m]['title'], r(cs(q, m)), ch[m]], 'mined': [w, s.docs[w]['title'], r(cs(q, w)), ch[w]], 'place of the marked abstract': 1 + sum(float(v) > cs(q, m) for v in X @ Q[row[q]])}
json.dump(o, open(f'{H}/extras.json', 'w'), indent=1); print(json.dumps(o, indent=None))
