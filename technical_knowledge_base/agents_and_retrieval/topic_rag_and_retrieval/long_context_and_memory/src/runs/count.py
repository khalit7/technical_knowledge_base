"""Counts parts A to D and writes out/needle_counts.json and out/claim_counts.json. CPU. Usage: count.py [A] [B] [C] [D]"""
import common as C, json, sys, os
import numpy as np
W, s = C.W, C.s; what = sys.argv[1:] or list('ABCD'); have = lambda n: os.path.exists(f'{C.BIG}/answers/{n}.json')
def say(k, v): print(k, json.dumps(v))
if 'A' in what:
    N = json.load(open(f'{C.OUT}/needles.json')); G = [n['city'] for n in N]; right = lambda n, a: n['name'].split()[1].lower() in a.lower(); R = {}
    def col(f, key): a = C.answers(f); x = [a[key(n)] for n in N]; return np.array([right(n, y['answer']) for n, y in zip(N, x)], float), x
    def add(name, f, key): v, x = col(f, key); R[name] = v; o['right'][name] = int(v.sum()); o['unknown'][name] = sum('unknown' in y['answer'].lower() for y in x); o['tokens'][name] = round(float(np.mean([y['tokens'] for y in x])))
    o = {'right': {}, 'unknown': {}, 'tokens': {}, 'by place': {}, 'diff': {}}; H = ('with', 'without')
    for h in H:
        for L in (0, 1000, 2000, 4000, 8000, 16000, 30000): add(f'{L} {h}', 'A_length2', lambda n: f"{n['id']}|{L}|{h}")
        o['by place'][h] = {str(L): {str(d): f"{int(sum(R[f'{L} {h}'][i] for i, n in enumerate(N) if n['depth'] == d))} of 40" for d in (.1, .3, .5, .7, .9)} for L in (8000, 16000, 30000)}
        o['diff'][f'{h}: 30000 minus 1000'] = C.ranges(R[f'30000 {h}'] - R[f'1000 {h}'], G)
    a = C.answers('A_length'); o['first version, with leave to say unknown'] = {k: {f'{L} {h}': sum(t(n, a[f"{n['id']}|{L}|{h}"]['answer']) for n in N) for h in H for L in (0, 1000, 2000, 4000, 8000, 16000, 30000)} for k, t in (('right', right), ('unknown', lambda n, x: 'unknown' in x.lower()))}
    o['diff']['the drop without minus the drop with'] = C.ranges((R['30000 without'] - R['1000 without']) - (R['30000 with'] - R['1000 with']), G)
    if have('A_place') and len(C.answers('A_place')) == 1200:
        for h in H:
            for d, m in ((0, 'first'), (.5, 'middle'), (1, 'last')): add(f'{m} {h}', 'A_place', lambda n: f"{n['id']}|{d}|{h}")
            for a, b in (('first', 'middle'), ('last', 'middle'), ('last', 'first')): o['diff'][f'{h}: {b} minus {a}'] = C.ranges(R[f'{b} {h}'] - R[f'{a} {h}'], G)
    if have('A_alike') and len(C.answers('A_alike')) == 400:
        for h in H: add(f'alike {h}', 'A_alike', lambda n: f"{n['id']}|{h}"); o['diff'][f'{h}: look-alikes minus none, 8000'] = C.ranges(R[f'alike {h}'] - R[f'8000 {h}'], G)
        a = C.answers('A_alike'); o['named someone else'] = {h: sum(not right(n, a[f"{n['id']}|{h}"]['answer']) and 'unknown' not in a[f"{n['id']}|{h}"]['answer'].lower() for n in N) for h in H}
    P = f'{C.BIG}/claude_cache.jsonl'; K = {j['note']: j for j in map(json.loads, open(P))}; o['claude'] = {}
    for L in (30000, 150000):
        k = [f"{n['id']}|{L}" for n in N if f"{n['id']}|{L}" in K]; o['claude'][str(L)] = {'right': sum(right(N[int(x.split('|')[0])], K[x]['answer']) for x in k), 'of': len(k), 'tokens': round(np.mean([sum(v or 0 for a, v in K[x]['usage'].items() if a != 'output_tokens') for x in k])) if k else 0, 'wren the same': int(sum(R[f'{L} without'][int(x.split('|')[0])] for x in k)) if L == 30000 else None}
    C.write('needle_counts', o); [say(k, v) for k, v in o.items()]
o = json.load(open(f'{C.OUT}/claim_counts.json')) if os.path.exists(f'{C.OUT}/claim_counts.json') else {}
v = lambda a: W.verdict(a['answer'])
def ok(a, q): return float(v(a) == s.label(q))
def cmp(f, a, b, Q): return C.ranges([ok(f(b, q), q) - ok(f(a, q), q) for q in Q], C.linked(Q))
S = {'the 188': C.A, 'the 112': C.NO, 'the 300': s.test}
if 'B' in what:
    a = C.answers('B'); f = lambda k, q: a[f'{q}|{k}']; ks = ['alone'] + [f'{n}|{h}' for n in (10, 30, 60) for h in ('near', 'random')]
    o['B'] = {'right of 188': {k: int(sum(ok(f(k, q), q) for q in C.A)) for k in ks}, 'unable': {k: sum(v(f(k, q)) == 'NEI' for q in C.A) for k in ks}, 'opposite': {k: sum(v(f(k, q)) in ('SUPPORT', 'CONTRADICT') and not ok(f(k, q), q) for q in C.A) for k in ks}, 'other': {k: sum(v(f(k, q)) == 'OTHER' for q in C.A) for k in ks}, 'tokens': {k: round(np.mean([f(k, q)['tokens'] for q in C.A])) for k in ks},
              'supported right of 124': {k: int(sum(ok(f(k, q), q) for q in C.A if s.label(q) == 'SUPPORT')) for k in ks}, 'near minus random': {n: cmp(f, f'{n}|random', f'{n}|near', C.A) for n in (10, 30, 60)}, 'minus alone': {k: cmp(f, 'alone', k, C.A) for k in ks[1:]}}
if 'C' in what:
    a = C.answers('C'); f = lambda k, q: a[f'{q}|{k}']; ks = [f'{n}|{h}' for n in (15, 30, 60, 80) for h in ('everything', 'search')]; U = json.load(open(f'{C.BIG}/passages_used.json'))
    o['C'] = {'right': {m: {k: int(sum(ok(f(k, q), q) for q in Q)) for k in ks} for m, Q in S.items()}, 'unable of the 188': {k: sum(v(f(k, q)) == 'NEI' for q in C.A) for k in ks}, 'opposite of the 188': {k: sum(v(f(k, q)) in ('SUPPORT', 'CONTRADICT') and not ok(f(k, q), q) for q in C.A) for k in ks}, 'tokens': {k: round(np.mean([f(k, q)['tokens'] for q in s.test])) for k in ks},
              'marked in the three, of 188': {n: sum(bool(set(U[f'{q}|{n}|search']) & set(s.rel[q])) for q in C.A) for n in (15, 30, 60, 80)}, 'everything minus search': {m: {n: cmp(f, f'{n}|search', f'{n}|everything', Q) for n in (15, 30, 60, 80)} for m, Q in S.items()}, 'everything, 80 minus 15': {m: cmp(f, '15|everything', '80|everything', Q) for m, Q in S.items()}}
if 'D' in what:
    a = C.answers('D'); f0 = lambda k, q: a[f'{q}|{k}']; U = json.load(open(f'{C.BIG}/passages_used.json'))
    f = lambda k, q: (f0(30, q) if v(f0(3, q)) == 'NEI' else f0(3, q)) if k == 'route' else f0(k, q); ks = [3, 10, 30, 60, 'route']; tk = lambda k, q: f0(3, q)['tokens'] + (f0(30, q)['tokens'] if v(f0(3, q)) == 'NEI' else 0) if k == 'route' else f0(k, q)['tokens']
    o['D'] = {'right': {m: {k: int(sum(ok(f(k, q), q) for q in Q)) for k in ks} for m, Q in S.items()}, 'unable of the 188': {k: sum(v(f(k, q)) == 'NEI' for q in C.A) for k in ks}, 'opposite of the 188': {k: sum(v(f(k, q)) in ('SUPPORT', 'CONTRADICT') and not ok(f(k, q), q) for q in C.A) for k in ks}, 'other of the 188': {k: sum(v(f(k, q)) == 'OTHER' for q in C.A) for k in ks}, 'tokens': {m: {k: round(np.mean([tk(k, q) for q in Q])) for k in ks} for m, Q in S.items()}, 'second reading': {m: sum(v(f0(3, q)) == 'NEI' for q in Q) for m, Q in S.items()},
              'marked with evidence in the prompt, of 188': {k: sum(bool(set(U[f'{q}|{k}']) & set(C.gold(q))) for q in C.A) for k in ks[:4]}, 'minus 3': {m: {k: cmp(f, 3, k, Q) for k in ks[1:]} for m, Q in S.items()}, 'route minus 30': {m: cmp(f, 30, 'route', Q) for m, Q in S.items()}, 'supported right of 124': {k: int(sum(ok(f(k, q), q) for q in C.A if s.label(q) == 'SUPPORT')) for k in ks}}
if set('BCD') & set(what): C.write('claim_counts', o); [print(p, *(f'\n   {k}: {json.dumps(x)}' for k, x in o[p].items())) for p in 'BCD' if p in what]
