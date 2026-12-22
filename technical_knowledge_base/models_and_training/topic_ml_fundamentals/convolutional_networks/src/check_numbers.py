"""The page's numbers and code against their sources. Run after build.sh:
   (three threads, no other number: the output of block 4 changes a little with it)
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=3 python -B src/check_numbers.py
1. every sum written in digits is worked out again at its printed precision; 2. every measured number in running text is rounded from out/*.json and must be on the page (the tables are built from the same files);
3. the maps worked by hand, the shapes and the counts are computed with PyTorch; 4. the input numbers of the first figure agree with the drawn photo; 5. the printed code is run again and must give the printed output."""
import contextlib, html, io, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../../src/world')]; sys.dont_write_bytecode = True
import numpy as np, torch
from torch import nn
from torch.nn import functional as F
from tables import J, pc
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', open(os.path.join(H, '../index.html')).read(), flags=re.S)
rows = [[re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', c))).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', raw, flags=re.S)]
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'</(?:t[dh]|p|li|summary|h\d)>', ' | ', raw)))).replace('\u2212', '-')
bad, done = 0, dict(chains=0, rows=0, numbers=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


def row(*cells):
    done['rows'] += 1
    if not any(r[:len(cells)] == list(cells) for r in rows): fail('NO SUCH ROW', cells)


def has(*ss):
    for s in ss:
        done['numbers'] += 1
        if s not in page: fail('NOT ON PAGE', s)


def val(e):
    e = e.replace(',', '').replace('\u00d7', '*').replace('\u00f7', '/').strip(' .')
    while e.count('(') > e.count(')') and e.startswith('('): e = e[1:].strip()
    return eval(e)


for m in re.finditer(r'(?<![A-Za-z(=\d.])(?!- )[\d(-][\d\s().,\u00d7\u00f7+-]*=[\d\s().,\u00d7\u00f7+=-]*[\d)]', page):       # a run of digits, signs and brackets with an equals sign in it
    parts = [x.strip(' ,') for x in m.group(0).split('=')]
    for a, b in zip(parts, parts[1:]):
        b = re.sub(r'(?<=\d)[.,] .*$', '', b); d = max(len(x) for x in re.findall(r'\.(\d+)|$', b))
        try: u, v = val(a), val(b)
        except Exception: print('not worked out:', a, '=', b); continue
        done['chains'] += 1
        if abs(u - v) > .5 * 10 ** -d + 1e-9: fail('ARITHMETIC', a, '=', b, 'is', u)
P = lambda v: pc(v) + '%'
M, Hv, C, D = (J(n) for n in ('main', 'halves', 'cures', 'depth'))
A, B, N = M['dense']['mean'], M['conv']['mean'], M['conv, no pooling']['mean']
row('network A, every unit sees every pixel', '33,025', P(A[0]), P(A[4]), P(A[7])); row("network B, this lesson's", '1,265', P(B[0]), P(B[4]), P(B[7]))
for k, n in (('dense', 'network A, fully connected'), ('conv, no pooling', 'shared filters, no pooling'), ('conv', 'network B: shared filters and pooling')): row(n, *map(P, Hv[k]['mean']))
for n, v in zip(('new parcels torn on the left: tear found', 'new parcels torn on the right: tear found', 'new parcels that are not torn: passed'), Hv['dense']['mean']): row(n, P(v))
has(f'keeps between {P(min(B[1:]))} and {P(max(B[1:]))}', f'Without pooling: {P(N[4])} at 0, {P(N[7])} at 3 to the right')
row('one layer, 115 filters', '1,266', '3 × 3', P(D['one layer of 115']['mean'][1])); row('two layers, network B', '1,265', '5 × 5', P(D['two layers']['mean'][1])); row('three layers', '1,257', '7 × 7', P(D['three layers']['mean'][1]))
one, two = (np.array(D[k]['runs'])[:, 1] for k in ('one layer of 115', 'two layers')); assert (two > one).all(); has(f'from {P(1 - one.mean())} to {P(1 - two.mean())}; it won in every one of ten runs')
from tables import WAYS, ways, asis
Z3 = {q: ways(q) for q in ('near', 'pale', 'inverted')}; KEPT = WAYS[3]; raw = lambda n: json.load(open(os.path.join(H, f'out/{n}.json')))
wins = lambda q, a, b, n: sum(x > y for x, y in zip(Z3[q][a][n]['runs'], Z3[q][b][n]['runs'])); W4 = lambda q, a, b: [wins(q, a, b, n) for n in ('20', '40', '100', '400')]; over = lambda q, k, n: sum(x > y for x, y in zip(Z3[q][k][n]['runs'], raw(q)['the old network as it is']['runs']))
for q, lab in (('near', 'near'), ('pale', 'between'), ('inverted', 'far')):
    assert raw('keep_' + q)['the old network as it is'] == raw(q)['the old network as it is']                 # both stages used the same ten old networks
    for n in ('20', '40', '100', '400'): row(lab, n, *(P(Z3[q][k][n]['mean']) for k in WAYS[:4]))
neg = raw('keep_inverted')['the old network on the negative, 1 - photo']['runs']; neg = sum(neg) / 10; m = lambda q, k, n: Z3[q][k][n]['mean']
b4 = lambda k, q='pale': P(m(q, k, '40')); lead = lambda n: 100 * (m('pale', KEPT, n) - m('pale', 'from scratch', n))
PR = raw('prepared'); pm = lambda q, k: P(sum(PR[q][k]['runs']) / 10)
for q, lab in (('near', 'near'), ('pale', 'between'), ('inverted', 'far')):
    assert PR[q]['as they are']['runs'] == raw(q)['the old network as it is']['runs']; row(lab, P(asis(q)), *(b4(k, q) for k in WAYS[:4]))
best = {'near': asis('near'), 'pale': sum(PR['pale']['stretched']['runs']) / 10, 'inverted': neg}; assert all(best[q] > m(q, k, '40') for q in best for k in WAYS)      # "in no style did training on 40 photos beat ..."
has(f'the network gets {P(neg)}', f"It gets {pm('pale', 'stretched')}", f"gets {pm('pale', 'matched')}", f'Near gets {P(asis("near"))}', f"is {lead('40'):.1f} points; with 20 photos {lead('20'):.0f}, with 400 only {lead('400'):.0f}", f"not {b4('everything')} from {b4(KEPT)}")
has(f"stretched: {pm('pale', 'stretched')}), test", f"40 of them: {b4(KEPT)}, from scratch {b4('from scratch')}", f"near {pm('near', 'matched')[:-1]} (", f"between {pm('pale', 'matched')[:-1]} (", f"far {pm('inverted', 'matched')[:-1]} (")
assert round((.65 - .10) / (.90 - .55), 2) == 1.57 and 100 / 40 == 2.5; has('0.90 and 0.55 here, a gap of 0.35; in parcels 0.65 and 0.10, a gap of 0.55', f"Between gets {pm('pale', 'matched')}, near {pm('near', 'matched')} instead of {P(asis('near'))}", f"(far: {pm('inverted', 'matched')})", f"between ({P(asis('pale'))}) and far ({P(asis('inverted'))})")
assert W4('near', KEPT, 'everything') == [10, 10, 9, 9] and W4('pale', KEPT, 'everything') == [10, 8, 10, 6] and W4('inverted', KEPT, 'everything') == [3, 0, 0, 0]
assert W4('near', WAYS[4], 'everything') == [10, 10, 10, 9] and W4('pale', WAYS[4], 'everything') == [9, 7, 7, 3] and W4('inverted', WAYS[4], 'everything') == [3, 0, 1, 2]
assert W4('inverted', 'from scratch', 'everything') == [3, 9, 8, 9] and wins('inverted', KEPT, 'from scratch', '20') == 5 and max(over('near', k, n) for k in WAYS for n in ('20', '40', '100')) <= 5
R1, O = J('arms'), J('more'); row('pooling, filters not shared', *map(P, R1['pooling, not shared']['mean'])); has(f"{P(R1['filters without pooling, pooled afterwards']['mean'][1])} of the tears on the right", f"1,270 weights gets {P(O['one layer of 5 x 5']['mean'][1])}")
v = O['1,024 units, moved photos, four times as many passes']['mean']; g, h = (O['network B, moved photos' + t]['mean'][1] for t in ('', ', four times as many passes')); has(f'({P(g)}, and {P(h)} with four times the passes)')
m = {k: J('main')[k]['mean'] for k in ('dense, small',)}; has(f"1,291 numbers gets {P(m['dense, small'][4])}")
a, w = C['moved photos, four times as many passes']['mean'], C['eight times as wide']['mean']; has(f'{P(a[2])} on moved parcels instead of {P(A[7])}, and {P(a[1])}', f'{P(1 - a[1])} mistakes on new photos against {P(1 - B[4])}', f'+{float(pc(w[1])) - float(pc(A[4])):.1f} points')
Z = J('photos'); assert 64000 / 125 == 512; has(f"125 photos ({P(Z['conv']['125']['mean'][0])}) is better than network A with 64,000 ({P(Z['dense']['64000']['mean'][0])})")
X = torch.zeros(6, 6); X[1, 1] = X[2, 2] = X[3, 3] = 1; X[5] = 1; K = torch.tensor([[2., -1, -1], [-1, 2, -1], [-1, -1, 2]]); R = F.conv2d(X[None, None], K[None, None])[0, 0]
assert R.tolist() == [[4, -2, -1, 0], [-2, 6, -2, -1], [-1, -2, 4, -1], [0, -1, -1, 2]] and F.max_pool2d(R[None], 2)[0].tolist() == [[6, 0], [0, 4]] and int(((R - 5) > 0).sum()) == 1 and float(F.relu(R - 5).max()) == 1
Y = torch.zeros(6, 6); Y[0, 3] = Y[1, 4] = Y[2, 5] = 1; Y[5] = 1; r = F.conv2d(Y[None, None], K[None, None])[0, 0]; assert r[0, 3] == 6 and int((r == 6).sum()) == 1 and r.max() == 6
n = lambda m: sum(p.numel() for p in m.parameters()); has(f'{n(nn.Conv2d(64, 128, 3)):,}', f'{n(nn.Conv2d(3, 32, 5)):,}', f'{n(nn.Conv2d(64, 128, 3, bias=False)):,}', f'{n(nn.Conv2d(64, 128, 1, bias=False)):,}', f'{n(nn.Conv2d(64, 128, 3, groups=4, bias=False)):,}', f'{n(nn.Conv2d(64, 128, 3, groups=64, bias=False)):,}', f'{n(nn.Conv2d(64, 64, 3, groups=64, bias=False)) + n(nn.Conv2d(64, 128, 1, bias=False)):,}')
assert nn.Conv2d(64, 128, 3, padding=1)(torch.zeros(8, 64, 56, 56)).shape == (8, 128, 56, 56) and nn.Conv2d(3, 32, 5)(torch.zeros(1, 3, 28, 28)).shape == (1, 32, 24, 24)
for z, k, p, s, m in ((16, 3, 0, 1, 14), (16, 3, 1, 1, 16), (16, 3, 1, 2, 8), (224, 7, 3, 2, 112), (224, 16, 0, 16, 14)): assert nn.Conv2d(1, 1, k, stride=s, padding=p)(torch.zeros(1, 1, z, z)).shape[-1] == m
E = json.loads(re.search(r'window\.CVD=(.*);', open(os.path.join(H, 'parts/22_js_cv_data.js')).read()).group(1)); a, b = E['inputs']; assert [v + 3 for v in a] == b
has(f"inputs {', '.join(map(str, a[:3]))} and {a[3]} on the left, and {', '.join(map(str, b[:3]))} and {b[3]} on the right")
G = {}
for i, b in enumerate(open(os.path.join(H, 'build_it.py')).read().split('# --- ')[1:], 1):
    o = io.StringIO()
    with contextlib.redirect_stdout(o): exec(b.split('\n', 1)[1], G)
    t = ' '.join(o.getvalue().split()).replace('\u2212', '-')
    if t not in page: fail('OUTPUT OF BLOCK', i, 'differs')
print(done, 'problems', bad); sys.exit(bool(bad))
