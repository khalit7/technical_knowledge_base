"""Everything the page prints from parts A to D (CPU): reads ~/kb_data/rag/l20/*.json, writes out/numbers.json (and prints it). Parts whose files are not there yet are skipped and named."""
from common import *
N = {}; g = linked(s.test); T = s.test; pc = lambda x, p: float(np.percentile(x, p)); have = lambda n: os.path.exists(f'{BIG}/{n}.json')
def dist(x): x = np.asarray(x, float); return {'median': round(pc(x, 50), 3), 'mean': round(float(x.mean()), 3), 'p5': round(pc(x, 5), 3), 'p95': round(pc(x, 95), 3), 'p99': round(pc(x, 99), 3), 'min': round(float(x.min()), 3), 'max': round(float(x.max()), 3)}
def got(r, sub=T): return {k: sum(right(q, r[q]['answer']) for q in l if q in r) for k, l in (('300', T), ('188', A), ('112', NO), ('contradicted, 64', [q for q in A if s.label(q) == 'CONTRADICT']), ('supported, 124', [q for q in A if s.label(q) == 'SUPPORT']))}
def against(a, b):
    """a minus b, right answers, points of 100"""
    out = {}
    for k, l in (('300', T), ('188', A), ('112', NO)): out[k] = ranges([right(q, a[q]['answer']) - right(q, b[q]['answer']) for q in l], linked(l))
    return out
gone = [n for n in ('calm1', 'calm2', 'as it was', 'one passage', 'cut passages', 'short answer', 'small', 'other-wren', 'other-small', 'claim first', 'fixed first', 'fixed first, nothing stored') if not have(n)]
def calm(n):
    d = load(n); R = d['rows']; st = {k: [r['stages'][k] for r in R.values()] for k in next(iter(R.values()))['stages']}; tot = [r['before wren'] + r['last'] for r in R.values()]; fst = [r['before wren'] + r['first'] for r in R.values()]; read = [r['first'] for r in R.values()]; write_ = [r['last'] - r['first'] for r in R.values()]
    i = sorted(range(300), key=lambda j: tot[j]); slow = i[-15:]; out = [r['out'] for r in R.values()]
    return {'machine before': d['before'], 'after': d['after'], 'stages, ms': {k: {a: round(1000 * b, 2) for a, b in dist(v).items() if a in ('median', 'mean', 'p95')} for k, v in st.items()}, 'wren reads, s': dist(read), 'wren writes, s': dist(write_), 'first word, s': dist(fst), 'last word, s': dist(tot), 'mean of every part, ms': {**{k: round(1000 * float(np.mean(v)), 2) for k, v in st.items()}, 'wren reads': round(1000 * float(np.mean(read)), 2), 'wren writes': round(1000 * float(np.mean(write_)), 2), 'all': round(1000 * float(np.mean(tot)), 2)},
            'tokens in': dist([r['in'] for r in R.values()]), 'tokens out': dist(out), 'reused': max(r['reused'] for r in R.values()), 'right': got(R), 'slowest 15': {'tokens out, mean': round(float(np.mean([out[j] for j in slow])), 1), 'tokens in, mean': round(float(np.mean([list(R.values())[j]['in'] for j in slow])), 1), 'claims': [T[j] if list(R)[j] == T[j] else list(R)[j] for j in slow]},
            'above the mean': sum(x > np.mean(tot) for x in tot), 'correlation of last word with tokens out': round(float(np.corrcoef(tot, out)[0, 1]), 3), 'tokens a second while writing, median': round(float(np.median([(r['out'] - 1) / (r['last'] - r['first']) for r in R.values() if r['out'] > 5])), 1), 'last word of every claim': [round(x, 3) for x in tot], 'first word of every claim': [round(x, 3) for x in fst], 'written by claim': out}
for n in ('calm1', 'calm2'):
    if have(n): N[n] = calm(n)
if have('calm1'):
    base = load('calm1')['rows']; before = np.array([base[q]['before wren'] for q in T])
    if have('calm2'): c2 = load('calm2')['rows']; N['the two passes'] = {'same answers': sum(base[q]['answer'] == c2[q]['answer'] for q in T)}
    l8 = json.load(open(W.path('..', 'l8', 'wren_merged.json'))); a8 = {q: l8['answers'].get('|'.join((q, *l8['three'][q]['10']))) or {'answer': l8['as it was'][q]} for q in T}; N['against lesson 8'] = {'lesson 8': got(a8), 'here': got(base), 'same verdict': sum(W.verdict(a8[q]['answer']) == W.verdict(base[q]['answer']) for q in T)}
    ex = '1270' if '1270' in base else T[0]; N['the self-harm claim'] = {k: base[ex][k] for k in ('answer', 'first', 'last', 'in', 'out', 'before wren', 'stages')}
    if have('as it was'): N['calm 1 and the same prompts of lesson 8'] = {'other three or order': sum(base[q]['three'] != l8['three'][q]['10'][:3] for q in T), 'other three': sum(set(base[q]['three']) != set(l8['three'][q]['10'][:3]) for q in T)}; base = load('as it was')['rows']      # from here on: equal passages
    N['work'] = {'as it was': {'right': got(base), 'first word, s': dist(before + [base[q]['first'] for q in T]), 'last word, s': dist(before + [base[q]['last'] for q in T]), 'in': round(float(np.mean([base[q]['in'] for q in T])), 1), 'out': round(float(np.mean([base[q]['out'] for q in T])), 1)}}
    for n in ('one passage', 'cut passages', 'short answer', 'small'):
        if have(n):
            r = load(n)['rows']; N['work'][n] = {'right': got(r), 'minus as it was': against(r, base), 'first word, s': dist(before + [r[q]['first'] for q in T]), 'last word, s': dist(before + [r[q]['last'] for q in T]), 'in': round(float(np.mean([r[q]['in'] for q in T])), 1), 'out': round(float(np.mean([r[q]['out'] for q in T])), 1), 'answers with no verdict word': sum(W.verdict(r[q]['answer']) == 'OTHER' for q in T), '"Unable"': sum(W.verdict(r[q]['answer']) == 'NEI' for q in T)}
if not {'calm1', 'small', 'other-wren', 'other-small'} & set(gone):
    w, m = load('other-wren'), load('other-small'); t = load('small')['rows']; lim = sorted({0.} | {round(m[q]['chance'], 4) for q in OTHER} | {1.01}); pair = lambda big, sm, L, C: sum(right(q, (sm if sm[q]['chance'] >= L else big)[q]['answer']) for q in C); wr = sum(right(q, w[q]['answer']) for q in OTHER)
    L = next(x for x in lim if pair(w, m, x, OTHER) >= wr); mix = {q: t[q] if t[q]['chance'] >= L else base[q] for q in T}; up = [q for q in T if t[q]['chance'] < L]; tm = [before[i] + t[q]['last'] + (base[q]['last'] if t[q]['chance'] < L else 0) for i, q in enumerate(T)]
    ff = [before[i] + (t[q]['first'] if t[q]['chance'] >= L else t[q]['last'] + base[q]['first']) for i, q in enumerate(T)]
    N['cascade'] = {'claims for the choice': len(OTHER), 'wren there': wr, 'small there': sum(right(q, m[q]['answer']) for q in OTHER), 'limit': L, 'pair there': pair(w, m, L, OTHER), 'wren still answers there': sum(m[q]['chance'] < L for q in OTHER), 'right': got(mix), 'minus wren alone': against(mix, base), 'wren still answers, of 300': len(up), 'first word, s': dist(ff), 'last word, s': dist(tm), 'on the claims the small model keeps': {'claims': 300 - len(up), 'small right': sum(right(q, t[q]['answer']) for q in T if q not in up), 'wren right': sum(right(q, base[q]['answer']) for q in T if q not in up)},
                    'other limits on the 536': {str(x): [pair(w, m, x, OTHER), sum(m[q]['chance'] < x for q in OTHER)] for x in (.5, .6, .7, .8, .9, .95, .99)}}
if not {'claim first', 'fixed first', 'fixed first, nothing stored'} & set(gone):
    a, b, c = (load(x)['rows'] for x in ('claim first', 'fixed first', 'fixed first, nothing stored')); f = lambda r: {'first word of wren, s': dist([r[q]['first'] for q in T]), 'last word of wren, s': dist([r[q]['last'] for q in T]), 'in': round(float(np.mean([r[q]['in'] for q in T])), 1), 'reused': dist([r[q]['reused'] for q in T]), 'right': got(r)}
    AW = load('as it was')['rows']; con = lambda r: ranges([right(q, r[q]['answer']) - right(q, AW[q]['answer']) for q in A if s.label(q) == 'CONTRADICT'], linked([q for q in A if s.label(q) == 'CONTRADICT'])); N['contradicted, minus as it was'] = {k: con(load(k)['rows'] if k != 'fixed first' else b) for k in ('short answer', 'one passage', 'fixed first')}      # added in review round 1
    N['same beginning'] = {'claim first': f(a), 'fixed first': f(b), 'fixed first, nothing stored': f(c), 'same text with and without the store': sum(b[q]['answer'] == c[q]['answer'] for q in T), 'same verdict': sum(W.verdict(b[q]['answer']) == W.verdict(c[q]['answer']) for q in T), 'fixed first minus claim first': against(b, a), 'fixed first minus as it was': against(b, AW), 'reused is a multiple of': int(np.gcd.reduce([r[q]['reused'] for r in (a, b) for q in T]))}
N['load'] = {}
RATES = {1: (2, 4, 6, 8, 10, 12, 14, 0), 6: (6, 8, 10, 12, 14, 0), 0: (6, 10, 14, 20)}
for most in RATES:
    for rate in RATES[most]:
        n = f'load-{most}-{rate}'
        if not have(n): gone.append(n); continue
        l_ = load(n); r = l_['rows']; z = lambda a, b: [x[a] - (x[b] if b else 0) for x in r]
        N['load'][f'{most}|{rate}'] = {'first word, s': dist(z('first', 'at')), 'last word, s': dist(z('last', 'at')), 'waits for the search, s': dist(z('search from', 'at')), 'waits for the reranker, s': dist(z('rerank from', 'search to')), 'reranker works, s': dist(z('rerank to', 'rerank from')), 'wren, first word after, s': dist(z('first', 'rerank to')), 'wren, last word after, s': dist(z('last', 'rerank to')), 'last arrival, s': round(max(x['at'] for x in r), 1), 'all done, s': round(max(x['last'] for x in r), 1), 'all through the reranker, s': round(max(x['rerank to'] for x in r), 1), "the server's own clock": {k: round(v, 4) for k, v in l_['server'].items()}, 'taken together, mean': round(float(np.mean([x['together'] for x in r])), 2)}
if have('calm1'):      # added in review round 1: how far the 95th percentile moves when the requests are drawn again (claims with a shared abstract together)
    k = g.max() + 1; idx = [np.flatnonzero(g == i) for i in range(k)]; r_ = np.random.default_rng(0)
    for n, w in (('last word', 'last word of every claim'), ('first word', 'first word of every claim')):
        x = np.array(N['calm1'][w]); m = [np.percentile(x[np.concatenate([idx[i] for i in r_.integers(0, k, k)])], 95) for _ in range(10000)]; N['calm1'][f'95th percentile of the {n}, drawn again'] = [round(float(v), 3) for v in np.percentile(m, [2.5, 97.5])]
    N['calm1']['saved with the two searches side by side, ms'] = round(1000 * float(np.mean([min(r['stages']['vector'] + r['stages']['by meaning'], r['stages']['by words']) for r in load('calm1')['rows'].values()])), 2)
N['missing'] = gone
if __name__ == '__main__': N = json.loads(json.dumps(N, default=lambda x: x.item())); write('numbers', N); print('missing:', gone); print(json.dumps({k: v for k, v in N.items() if k not in ('calm1', 'calm2')}, indent=0)[:9000]); print({k: {a: b for a, b in N[k].items() if 'every claim' not in a and a != 'written by claim'} for k in ('calm1', 'calm2') if k in N})
