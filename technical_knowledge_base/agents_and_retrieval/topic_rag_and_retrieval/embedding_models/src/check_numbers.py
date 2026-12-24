"""The lesson's numbers against runs/out.json: each phrase is formatted from the run and must stand in the built page. Usage: python3 -B check_numbers.py"""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); o = json.load(open(f'{H}/runs/out.json'))
s = open(f'{H}/../index.html').read(); s = s[s.index('id="t-read"'):s.index('id="t-adv"')]
s = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).replace('−', '-'); s = re.sub(r' ([.,;:)])', r'\1', s); bad = n = 0
def has(*ps):
    global bad, n
    for p in ps:
        n += 1
        if p not in s: bad += 1; print('NOT ON PAGE:', p)
f = lambda x, d=3: f'{x + 1e-9:.{d}f}'
T, L, C, S, P, N = (o[k] for k in ('tiny', 'library', 'cut', 'scale', 'prefix', 'names')); B = T['by hand']; Z = T['unit vectors, first 8']
for a, b, v in T['pairs'][:3]: has(f'{b if a == "environmental" else b} no {f(v)}')
has(f"river (to compare) no {f(T['pairs'][5][2])}", f"close: {f(T['pairs'][7][2])}")
c, t, g = (Z[k][:2] for k in ('claim', 'twins', 'gut')); dot = lambda a, b: a[0] * b[0] + a[1] * b[1]; ln = lambda a: dot(a, a) ** .5
has(f'{f(c[0])} × {f(t[0])} + {f(c[1])} × {f(t[1])} = {dot(c, t):.6f}', f'{dot(c, t):.6f} / ({ln(c):.5f} × {ln(t):.5f}) = {f(dot(c, t) / ln(c) / ln(t))}', f'{dot(c, g):.6f} / ({ln(c):.5f} × {ln(g):.5f}) = {f(dot(c, g) / ln(c) / ln(g))}')
for k, lab in (('2', 'first 2'), ('100', 'first 100'), ('200', 'first 200'), ('384', 'all 384')): has(f"{lab} {f(B['running sum, twins'][k])} {f(B['running sum, gut'][k])}")
has(f"versions is {f(T['opposites']['self-harm, turned round'][1])}", f"cosine of {f(T['opposites']['obesity, with not'][1])}")
w = T['weight, cosines after the network'].values(); has(f'{min(w):.2f} to {max(w):.2f}'); q = T['no network']['obesity']; has(f'obesity claim ({f(q[0][1])})', f'second ({f(q[1][1])})')
has(f"for {o['static']['first 3 of the 188']} of 188 claims", f"section 3): nDCG@10 {f(o['static']['ndcg@10 (300)'])}")
tw = T['twins']; first = [x[0] for x in tw['first 8 of each token vector']]; assert abs(sum(first) - 5.580) < .002; has(f"{tw['mean, first 8'][0]:.4f} / {f(tw['length of the mean'])}", f"{tw['unit, first 8'][0]:.4f}", f"{tw['mean, first 8'][1]:.4f}")
for m, lab in (('bm25', 'BM25 (words)'), ('minilm', 'MiniLM (meaning)'), ('bge', 'bge-small (meaning)')): has(f"{lab} {L['188'][m]['in the first 3']} {f(L['300'][m]['recall@10'])} {f(L['300'][m]['ndcg@10'])}")
d = lambda x, k=1, p=3: (f"{k * x['diff'] + (1e-9 if x['diff'] > 0 else -1e-9):.{p}f}", f"({k * x['low']:.{p}f} to {k * x['high']:.{p}f})")
K = o['linked']; h = lambda x, k=100, p=1: f"{x['diff'] * k + (1e-9 if x['diff'] > 0 else -1e-9):.{p}f} ({x['low'] * k + (1e-9 if x['low'] > 0 else -1e-9):.{p}f} to {x['high'] * k + 1e-9:.{p}f})".replace('-0.0 (', '0.0 (')
sg = lambda v: v if v[0] == '-' else '+' + v
for a, st, m, k, p in (('MiniLM', '188', 'minilm, hit@3', 100, 1), ('bge-small', '188', 'bge, hit@3', 100, 1), *((a, st, m + ', ndcg@10', 1, 3) for st in ('300', '188') for a, m in (('MiniLM', 'minilm'), ('bge-small', 'bge')))):      # the box of section 6: difference, plain range, stricter range
    e = K[st][m]; pl, li = (h(e[z], k, p).split(' (') for z in ('plain', 'linked')); has(f"{a}, {'first three' if 'hit' in m else 'nDCG@10'}, {st} claims {sg(li[0])} {pl[1][:-1]} {li[1][:-1]}")
e = h(K['188']['minilm, hit@3']['plain']); assert -.05 < K['188']['minilm, hit@3']['linked']['high'] * 100 < .05; has(f"{e.split(' (')[0]} of a hundred claims ({e.split(' (')[1]}. The stricter range ends exactly at 0.0", ' '.join(d(L['300']['paired, minus bm25']['minilm']['ndcg@10'])), f"+{' '.join(d(L['300']['paired, minus bm25']['bge']['ndcg@10']))}, but the stricter range, {h(K['300']['bge, ndcg@10']['linked'], 1, 3).split(' (')[1][:-1]}, contains 0")
g = [K[st]['bge, hit@3']['with minus without'] for st in ('188', '320')]; assert g[0]['high'] < 0 < g[1]['high']; has(*(f"({h(x).replace(' (', ', ')}" for x in g))
V = o['merge']; q = next(x for x in V['lost'] if x['claim'] == '1024'); assert q['marked, place in bm25, minilm, merged'] == [1, 41, 6] and all(max(y) <= 20 for y in q['places in bm25 and minilm of those above it']); has(f"the merging loses {len(V['lost'])} and gains {len(V['gained'])} others", f"{V['claims with one marked abstract, of 300']} of the 300 claims have a single marked abstract")
y = V['phrases']; has(f"Of the {y['tried']} phrases, {y['with an obvious home']} clearly", f"{y['closest to it']} of them are closest", f"{len(y['not'])} are not")
plus = lambda v: v if v[0] == '-' or v.startswith('0.0 ') else '+' + v
for st in ('188', '320'):
    for g, lab in (('with a name', 'with a name'), ('without', 'without')): k = K[st]['with a name']; has(f"{st}, {lab} ({k if g[4:5] == ' ' else K[st]['claims'] - k}) {plus(h(K[st]['minilm, hit@3'][g]))} {h(K[st]['minilm, ndcg@10'][g], 1, 3)}")
    assert all(K[st][f'minilm, {m}']['with minus without']['low'] < 0 < K[st][f'minilm, {m}']['with minus without']['high'] for m in ('hit@3', 'ndcg@10'))
has(f"320, all {plus(h(K['320']['minilm, hit@3']['linked']))} {h(K['320']['minilm, ndcg@10']['linked'], 1, 3)}", plus(h(K['320']['bge, hit@3']['linked'])), f"{K['two first threes together, passages on average']:.1f} on average", f"it is {K['joined list, first 3 of the 188']}: no more than BM25 alone")
has(f"lesson 1), for {o['static-idf']['first 3 of the 188']}. With"); A = o['near']
for p in ('infant size at birth', 'the weight of a placenta'): has(f"\"{p}\" {f(A[p]['claim'])} {f(A[p]['placenta'])} {f(A[p]['menopause'])}")
G = o['compass']; assert G['2 numbers, 300 random sets of four arrows: most pairs reached'] == 4 and len(G['3 numbers: pairs that come first']) == 6 and 'north+south' not in G['2 numbers, 36,000 questions round the circle: pairs that come first']
q = G['3 numbers, question (0, 0, 1)']; has('north 0, 0.8, 0.6 %.1f south 0, -0.8, 0.6 %.1f east 0.8, 0, -0.6 %.1f west -0.8, 0, -0.6 %.1f' % (q['north'], q['south'], q['east'], q['west'])); q = G['2 numbers, question (0.6, 0.8)']; has(f"north is {q['north']:.1f}, with south {q['south']:.1f}")
x = L['188']['first 3, bm25 and minilm']; has(f"for {x['both']}. Then {x['words only']} are found by words only, {x['meaning only']} by meaning only, and {x['neither']} by neither", f"for {188 - x['neither']} of the 188"); x = L['188']['first 3, bm25 and bge']; has(f"both {x['both']}, words only {x['words only']}, meaning only {x['meaning only']}, neither {x['neither']}")
for r in L['one only (188), place of the first marked abstract']:
    if r[0] == '1088': has(r[5], f'Place with BM25: {r[1]}. With MiniLM: {r[2]}')
    if r[0] == '1024': has(r[5], f'Place with BM25: {r[1]}. With MiniLM: {r[2]}')
has(f"{C['abstracts over 256 tokens']:,} of the 5,183", f"The abstract has {C['twins']['tokens']}", f"tokens {C['twins']['our sentence starts after'] + 1} to {C['twins']['our sentence ends at']}", f"place {C['read 256']['twins abstract at']}", f"place {C['read 512']['twins abstract at']}", f"{C['pairs whose first evidence sentence ends after 256']} of the {C['claim and abstract pairs with evidence']}, even", f"claim is {f(C['obesity claim']['whole abstract, first 256 tokens'])}")
for k in ('64', '128', '256', '512'): has(f"{k} {C['read ' + k]['first 3 of the 188']} {f(C['read ' + k]['ndcg@10 (300)'])}")
has(' '.join(d(C['paired nDCG@10 (300), 512 minus 256'])))
for m, lab in (('minilm', 'MiniLM'), ('qwen3', 'Qwen3-Embedding-0.6B'), ('bge', 'bge-small')): has(f"{lab} {S[m]['random, median']:.2f} {S[m]['marked, median']:.2f}")
has(f"for {S['bge']['claims whose best is over .7']} of 300 claims, and for {S['bge']['best over .7 and not marked']} of these", ' '.join(d(P['bge']['without minus with'])), f"{f(P['bge']['without'])} against {f(P['bge']['with'])}", f"{f(P['qwen3']['without'])} against {f(P['qwen3']['with'])}")
W = o['two']; has(f"twins alone {f(dict(W['alone'])['twins'])} 1", f"twins, then jail {f(W['twins then jail'])} 5", f"jail, then twins {f(W['jail then twins'])} 5")
p3 = {'North': (0, .8, .6), 'south': (0, -.8, .6), 'East': (.8, 0, -.6), 'west': (-.8, 0, -.6)}; nm = {'north': 'North', 'south': 'south', 'east': 'East', 'west': 'west'}      # the six questions of section 10's box
for a, b, q in (('north', 'south', (0, 0, 1)), ('east', 'west', (0, 0, -1)), ('north', 'east', (.6, .8, 0)), ('north', 'west', (-.6, .8, 0)), ('south', 'east', (.6, -.8, 0)), ('south', 'west', (-.6, -.8, 0))):
    c = {k: sum(x * y for x, y in zip(q, p3[v])) for k, v in nm.items()}; assert set(sorted(c, key=c.get)[2:]) == {a, b} and max(c[k] for k in c if k not in (a, b)) < 0; has(f"{a.capitalize()} and {b}: ({', '.join(f'{x:g}' for x in q)})")
    if q[2] == 0: assert sorted(round(c[k], 2) for k in (a, b)) == [.48, .64]
print(n, 'phrases,', bad, 'missing'); sys.exit(bad > 0)
