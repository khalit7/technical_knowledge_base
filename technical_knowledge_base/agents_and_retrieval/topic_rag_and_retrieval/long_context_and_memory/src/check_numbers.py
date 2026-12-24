"""Compare the page's numbers with the recorded runs. Usage (from anywhere): python3 -B check_numbers.py
Every phrase is formatted from out/*.json and must be in the built page's text."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); L = lambda n: json.load(open(f'{H}/out/{n}.json')); N, K, M, T, X, G, S, Q, B0 = (L(n) for n in ('needle_counts', 'claim_counts', 'memory_counts', 'seconds', 'example', 'changed', 'changed_fact', 'claude_claims', 'library')); B, C, D = K['B'], K['C'], K['D']; R = N['right']
s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', open(f'{H}/../index.html').read(), flags=re.S)
s = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).replace('−', '-'); s = re.sub(r' ([.,;:)])', r'\1', s); bad = n = 0
def has(*ps):
    global bad, n
    for p in ps:
        n += 1
        if re.sub(r'\s+', ' ', p) not in s: bad += 1; print('NOT ON PAGE:', p)
def d(v, neg=0): a, b, c = (v['diff'], v['low'], v['high']) if not neg else (-v['diff'], -v['high'], -v['low']); return (f'{a:+.1f}' if a else '0.0') + f' ({b:.1f} to {c:.1f})'
# start, 1
E = X; has(f"{B0['abstracts']:,} abstracts", '1.7 million', f"{E['search']['tokens']} {E['everything']['tokens']:,}", f"{E['search']['tokens'] * 2 / 1e6:.4f}", f"{E['everything']['tokens'] * 2 / 1e6:.3f}", f"{E['everything']['tokens'] / E['search']['tokens']:.0f} times as many tokens", E['search']['answer'][:100], E['everything']['answer'])
P = T['on the page']; assert T['claim on the page'] == '873'; has(f"{P['search']['end']:.2f} {P['everything']['end']:.2f}")
m = T['median of 10']; has(f"first word came after {m['80 anew']['first']:.2f} seconds; with their beginning stored, after {m['80 stored']['first']:.2f}")
# 2
assert all(R[f'{k} with'] == 200 for k in (0, 1000, 2000, 4000, 8000, 16000)) and R['0 without'] == R['2000 without'] == 200
F = N['first version, with leave to say unknown']; has(f"200 of 200 up to 16,000 tokens, and {R['30000 with']} at 30,000", f"200 at 2,000 tokens, {R['8000 without']} at 8,000, and {R['30000 without']} at 30,000", 'loses {} of 200 right answers: {:.1f} of a hundred'.format(R['1000 without'] - R['30000 without'], -N['diff']['without: 30000 minus 1000']['diff']), '26.5 to 45.0', f"wren had {N['claude']['30000']['wren the same']} of the same 40", f"from {F['right']['1000 with']} of 200 at 1,000 tokens to {F['right']['30000 with']} at 30,000. The other {F['unknown']['30000 with']} answers")
assert N['diff']['without: 30000 minus 1000']['low'] == -45.0 and N['diff']['without: 30000 minus 1000']['high'] == -26.5 and N['claude']['30000']['right'] == 40 and N['claude']['150000']['right'] == 20
# 3
has(f"first {R['first without']} in the middle {R['middle without']} last {R['last without']}", '{diff} of a hundred ({low} to {high})'.format(**N['diff']['without: middle minus first']), '{} ({} to {})'.format(*(-N['diff']['without: middle minus last'][k] for k in ('diff', 'high', 'low'))), f"{R['first with']}, {R['middle with']} and {R['last with']}")
# 4
has(f"200 right without the ten, {R['alike with']} with them", f"{R['8000 without']} right without the ten, {R['alike without']} with them", d(N['diff']['without: look-alikes minus none, 8000']).replace(' (', ' of a hundred (', 1), f"that makes {B['right of 188']['alone']} right")
for k in (10, 30, 60): has(f"{k} {B['right of 188'][f'{k}|near']} {B['right of 188'][f'{k}|random']} {d(B['near minus random'][str(k)])}")
has(f"{d(B['minus alone']['60|near'])} with near misses, {d(B['minus alone']['60|random'])} with random")
# 5
for k in (15, 30, 60, 80): has(f"{C['tokens'][f'{k}|everything']:,} {C['right']['the 188'][f'{k}|everything']} {C['right']['the 188'][f'{k}|search']} {d(C['everything minus search']['the 188'][str(k)])}")
has(f"\"Unable\" for {C['unable of the 188']['80|everything']} of the 188 when it had everything, for {C['unable of the 188']['80|search']}", f"{C['right']['the 112']['80|everything']} against {C['right']['the 112']['80|search']} right at 80 abstracts: {d(C['everything minus search']['the 112']['80'])}", f"those 39, with all 80 abstracts: {Q['right']} right")
assert all(v == 188 for v in C['marked in the three, of 188'].values()) and Q['of'] == 39 == X['of the 188: search right, everything wrong']
x = lambda t: t * 1200 * 2 / (2.5 + (t - 1) * .1); has(f'= {x(10):,.0f} tokens', f'For 100 questions it is {x(100):,.0f}', f'= ${10 * 1200 * 2 / 1e6:.3f}', f'= ${10 * 27000 * 2 / 1e6:.2f}', f'= ${27000 * 3.4 / 1e6:.3f}', f'= ${10000 * 12.4 / 1e6:.3f}', f'= ${100 * 1200 * 2 / 1e6:.2f}')
# 6
r, t = D['right'], D['tokens']['the 300']
for k, name in (('3', 'first 3'), ('10', 'first 10'), ('30', 'first 30'), ('60', 'first 60'), ('route', 'first 3; after "Unable", first 30')): has(f"{name} {t[k]:,} {r['the 188'][k]} {r['the 112'][k]}")
m = D['minus 3']; has(f"for {D['second reading']['the 300']} of the 300", d(m['the 188']['route']).replace(' (', ' of a hundred (', 1), d(m['the 112']['route']), f"{r['the 300']['route']} right against {r['the 300']['3']}, {d(m['the 300']['route'])}", *(d(m['the 188'][k]) for k in ('10', '30', '60')), *(d(m['the 112'][k]) for k in ('10', '30', '60')), d(D['route minus 30']['the 188']), f"for {D['marked with evidence in the prompt, of 188']['3']} of the 188, the first 60 for {D['marked with evidence in the prompt, of 188']['60']}", f"{t['60'] / t['3']:.0f} times as many tokens")
# 7
F2 = L('changed_fact'); Z = L('recount'); a = M['right']['all']; k = M['tokens']; df = M['diff']; now = 'changed, asked about now'; u = lambda v: f"{abs(v['diff'])} of a hundred ({abs(v['low'])} to {abs(v['high'])})"
has(f"{F2['talks']} conversations, {F2['tokens']:,} tokens", F2['q'], F2['a'], f"in {G['the old version ranked first']} of the {G['both found']} cases", f"from {G['right of both']['full pieces, no dates']} to {G['right of both']['full pieces']} of 48: {d(G['both: dates minus none'])}", f"For {G['both found']} of the {G['asked about now']} questions", f"{G['right of both']['full pieces, rule']} instead of 43: {d(G['both: rule minus dates'])}", f"For {G['asked about now']} of the 72", f"agreed on {G['hand and judge agree of 60']}")
has(f"in the order of the search: {M['right'][now]['full pieces, no dates']} right. With dates, oldest first: {M['right'][now]['full pieces']}, {d(df[now + ': full pieces minus full pieces, no dates'])}", f"from {M['right'][now]['full pieces, no dates']} to {M['right'][now]['full pieces']} of {G['asked about now']}")
for name, y in (('the newest that fit', 'full newest'), ('5 rounds found', 'full pieces'), ('all notes', 'full summaries'), ('everything', 'short everything'), ('5 rounds found', 'short pieces'), ('all notes', 'short summaries')): has(f'{name} {k[y]:,} {a[y]}')
has(u(df['all: full pieces minus full newest']), d(df['all: short everything minus short pieces'], 1), 'by {diff} ({low} to {high})'.format(**df['all: full pieces minus full summaries']))
has(f"everything against all notes: {d(df['all: short everything minus short summaries'])}")
assert C['right']['the 188']['30|everything'] < C['right']['the 188']['30|search'] and C['everything minus search']['the 188']['30']['high'] < 0
# after the first review
o = lambda v: '{} to {}'.format(*sorted((abs(v['low']), abs(v['high'])))); b = N['by place']['without']['30000']
has(f"found {b['0.9']}, no better than the {b['0.1']} at 10%", 'loss is ' + o(Z['without: 30000 minus 1000']), f"{o(Z['without: middle minus first'])} and {o(Z['without: middle minus last'])}", f"{N['tokens']['8000 without']:,} to {N['tokens']['alike without']:,} tokens", f"share {Z['texts']} texts", f"In {len(Z['of the 48, the newer round states a plan'])} of the 48 the newer round states only a plan", f"in {len(Z['of the 48, the reference is the earlier value'])} its answer")
assert Z['newest that fit, medians']['conversations'] == 10 and len(Z['of the 48, wrong with dates']) == 48 - 43 and Z["said once, short reference, wrong from all notes"]["the reference's words stand in the notes"] > 0
print(n, 'phrases,', bad, 'missing'); sys.exit(bad > 0)
