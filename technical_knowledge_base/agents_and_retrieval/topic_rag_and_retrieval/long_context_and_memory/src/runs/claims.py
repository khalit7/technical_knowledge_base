"""Jobs of parts B, C, D: wren's claims with near misses or noise, small libraries, generous search. CPU."""
import common as C, random, json
W, s = C.W, C.s; run = {q: [d for d, _ in l] for q, l in W.run('scifact', 'rrf-minilm').items()}; r = random.Random(16); J = []; use = {}
full = C.W.run('scifact', 'bm25'); print('merged list length', min(map(len, run.values())), 'to', max(map(len, run.values())))
ids, X = W.vectors('scifact', 'minilm', 'docs'); row = {d: i for i, d in enumerate(ids)}; qi, Q = W.vectors('scifact', 'minilm', 'claims'); at = {q: i for i, q in enumerate(qi)}; ALL = list(s.docs)
def deep(q, n):
    """The first n of the merged list, made as in the world (lists of 1,000, k = 60) but not cut at 100."""
    a = [d for d, _ in full[q]]; b = [d for d, _ in W.search(Q[[at[q]]], X, ids)[0]]; return [d for d, _ in W.rrf([a, b], depth=n)]
D = {q: deep(q, 200) for q in s.test}; assert all(D[q][:20] == run[q][:20] for q in s.test)
LIM = 32768 - 200
def fit(q, l, keep=()):
    """Too long for the window: leave out passages from the end (never the marked ones in `keep`) until it fits."""
    l = l[:]
    while sum(map(C.size, l)) > LIM - 300: l.remove([d for d in l if d not in keep][-1])
    return l
# B
for q in C.A:
    g = C.gold(q); near = [d for d in D[q] if d not in s.rel[q]]; far = [d for d in ALL if d not in set(D[q]) and d not in s.rel[q]]; rnd = r.sample(far, 60)
    J.append({'key': f'{q}|alone', 'prompt': C.check(q, g), 'new': 120}); use[f'{q}|alone'] = g
    for n in (10, 30, 60):
        slots = sorted(r.sample(range(n), len(g))); gg = r.sample(g, len(g))
        for how, pool in (('near', near), ('random', rnd)):
            # near: a random order too, so that rank and place do not mix
            o = pool[:n - len(g)]; o = r.sample(o, len(o)); l = o[:]
            for a, d in zip(slots, gg): l.insert(a, d)
            assert len(l) == n == len(set(l)) and [l[a] for a in slots] == gg
            l = fit(q, l, g)
            J.append({'key': f'{q}|{n}|{how}', 'prompt': C.check(q, l), 'new': 120}); use[f'{q}|{n}|{how}'] = l
C.save('B', J); big = [j['key'] for j in J if '|60|' in j['key'] and C.n_tok(j['prompt']) > LIM]; print('B too long:', len(big), big[:5])
# C
order = s.test[:]; r.shuffle(order); J = []
for g in range(30):
    qs = order[10 * g:10 * g + 10]; must = list(dict.fromkeys(d for q in qs for d in s.rel[q])); rest = [d for d in ALL if d not in must]; fill = r.sample(rest, 80)
    lib = must + fill
    for n in (15, 30, 60, 80):
        n0 = max(n, len(must)); l = lib[:n0]; l = random.Random(g * 100 + n).sample(l, len(l)); bm = W.BM25({d: s.texts[d] for d in l}); Y = X[[row[d] for d in l]]
        for q in qs:
            top = [d for d, _ in W.rrf([[d for d, _ in bm.search(s.claims[q], 1000)], [d for d, _ in W.search(Q[[at[q]]], Y, l)[0]]])][:3]
            for how, x in (('everything', l), ('search', top)): k = f'{q}|{n}|{how}'; J.append({'key': k, 'prompt': C.check(q, x), 'new': 120}); use[k] = x
C.save('C', J); big = [j['key'] for j in J if '|80|' in j['key'] and C.n_tok(j['prompt']) > LIM]; print('C too long:', len(big), big[:5])
# D
J = []
for q in s.test:
    for n in (3, 10, 30, 60): k = f'{q}|{n}'; J.append({'key': k, 'prompt': C.check(q, fit(q, D[q][:n])), 'new': 120}); use[k] = fit(q, D[q][:n])
C.save('D', J); big = [j['key'] for j in J if j['key'].endswith('|60') and C.n_tok(j['prompt']) > LIM]; print('D too long:', len(big), big[:5])
json.dump(use, open(f'{C.BIG}/passages_used.json', 'w')); tot = sum(C.size(d) for d in ALL); C.write('library', {'abstracts': len(ALL), 'tokens': tot, 'per abstract': round(tot / len(ALL), 1)}); print(tot)
