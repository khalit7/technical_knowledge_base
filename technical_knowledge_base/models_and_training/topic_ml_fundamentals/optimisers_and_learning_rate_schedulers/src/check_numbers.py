"""The lesson's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/mlf/venv/bin/python -B src/check_numbers.py
1. every "a × b + c = e" chain written in digits on the Reading tab is worked out again, at its printed precision;
2. every table of the lesson is compared with out/*.json (compute.py) or worked out here by hand;
3. facts that the text states in words are asserted, and the printed code and output must be the real ones (rerun here).
The Advanced tab has its own checks: recompute.py, ns_data.py, checks/, check_stages.mjs."""
import contextlib, html, io, json, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(H, '../../src/world'))
built = open(os.path.join(H, '../index.html')).read(); built = built[built.index('id="t-read"'):built.index('id="t-adv"')]
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', built, flags=re.S)
raw = re.sub(r'<sup>(.*?)</sup>', lambda m: '^' + re.sub(r'<[^>]+>', '', m.group(1)), raw)
clean = lambda t: re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', re.sub(r'[ \u00a0]+', ' ', t).replace('−', '-').replace('’', "'").replace('²', '^2'))
page = clean(html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))); O = {n: json.load(open(os.path.join(H, 'out', n + '.json'))) for n in 'hand slopes sweep patience schedules long warmup first rare round1 muon batch curves blocks page'.split()}
bad = 0; done = dict(chains=0, rows=0, facts=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?\)?(?:\^2)?'
for line in page.split('\n'):
    line = re.sub(r'√\((\d+ \+ \d+)\)', lambda m: f'({eval(m.group(1)) ** .5:.12f})', line); line = line.replace('√(1 + 1 + 1 + 1)', '(4 ** .5)'); line = re.sub(r'√(\d+(?:\.\d+)?)', lambda m: f'({float(m.group(1)) ** .5:.12f})', line)
    for m in re.finditer(rf'(?<![\w.%]){num}(?: [×÷+/-] {num})+(?: = {num}(?: [×÷+/-] {num})*)* = ([+-]?\d+(?:\.\d+)?)', line):
        *L, r = m.group(0).split(' = '); d = len(r.partition('.')[2])
        for e in L:
            if e.count('(') != e.count(')'): continue
            v = eval(e.replace('×', '*').replace('÷', '/').replace('^', '**')); done['chains'] += 1
            if abs(v - float(r)) > .5 * 10 ** -d + 1e-9: fail('ARITHMETIC', m.group(0), 'is', v)
tables = [[[clean(html.unescape(re.sub(r'<[^>]+>', '', c))).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', t, flags=re.S)] for t in re.findall(r'<table.*?</table>', raw, flags=re.S)]


def row(first, *cells):
    done['rows'] += 1
    if not any(r and r[0] == first and r[1:1 + len(cells)] == [str(c) for c in cells] for t in tables for r in t): fail('ROW NOT ON PAGE', first, cells, [r for t in tables for r in t if r and r[0] == first])


def has(*ss):
    for s in ss:
        done['facts'] += 1
        if s not in page: fail('NOT ON PAGE', s)


def so(ok, what):
    done['facts'] += 1
    if not ok: fail('NOT TRUE', what)


f = lambda v, d: f'{v:.{d}f}'; near = lambda a, b, t: abs(a - b) <= t; h, S, PG = O['hand'], O['sweep'], O['page']; cells = lambda d: {k: v for k, v in d.items() if k != 'best'}
# the puzzle
P0, A0 = cells(S['default']['plain']), cells(S['default']['Adam']); so(len(P0) == 7 and list(P0)[0] == '0.01' and list(P0)[-1] == '10.0' and {k: v['learned'] for k, v in P0.items() if v['learned']} == {'1.0': 1, '3.0': 1} and sum(v['runs'] for v in P0.values()) == 224, 'plain: seven step sizes, 2 of 224 learn'); so(all(S['default'][o][S['default'][o]['best']]['learned'] == 32 for o in ('RMSprop', 'Adam', 'AdamW')), 'the three that divide: 32 of 32'); so(sum(v['runs'] for v in S['default']['momentum'].values() if isinstance(v, dict)) == 256, '256 runs')
so(all(A0[k]['learned'] == 32 for k in ('0.001', '0.003', '0.01', '0.03')), 'Adam: 32 of 32 from 0.001 to 0.03'); z = O['slopes']['8 x 32, default']; so(near(z['largest over smallest slope size'], 3700, 50), 'slopes 3,700 apart'); so(f(P0['0.1']['share'], 3) == '0.480', 'share loss')
# 1
n = h['steps until within 1%']; row('0.5', *n['0.5']); row('50', 'never', n['50'][1]); so(n['50'][0] is None, 'a explodes')
def steps(lr, c):
    w = 0; k = 0
    while abs(w - 2) > .02: w -= lr * c * (w - 2); k += 1
    return k
row('1.98', steps(1.98, 1), steps(1.98, .01)); so(min(max(steps(s, 1), steps(s, .01)) for s in np.arange(.5, 1.999, .01)) >= 228, '1.98 is about the best')
g = lambda v: np.format_float_positional(float(f'{v:.2g}'), trim='-'); s = z['slopes']; row('typical slope', *[g(s[i]) for i in (0, 2, 4, 6, 8)]); row('a plain step of 0.1 moves its weights by', *[g(z['first update moves a weight by']['plain 0.1'][i]) for i in (0, 2, 4, 6, 8)]); so(near(z['weights'][0], .24, .005), 'weights 0.24')
r = O['rare']['inboxes'][0]; so(f(r['share on'], 2) == '0.07' and f(r['slope of its weight'], 3) == '0.027' and f(r['slope of the base'], 2) == '0.33' and round(r['slope of the base'] / r['slope of its weight']) == 12, 'rare clue')
R1 = O['round1']; so([P0['1.0']['learned']] + [R1[f'opt plain, lr 1.0, passes {p}']['learned'] for p in (10, 20)] == [1, 20, 26], 'plain steps, more passes'); has('1 of 32 runs had learned after four passes, 20 after ten and 26 after twenty'); so(np.median(R1['plain 10']['difference, end']['all']) == 0 and min(R1['plain 10']['share that did not move, update 200']) > .99, 'step size 10: dead'); H8 = O['slopes']['8 x 32, He']; so(round(H8['largest over smallest slope size']) == 21 and near(H8['slopes'][0], .010, 5e-4) and near(H8['slopes'][8], .22, .005), 'He: 21 times'); so(all(200 <= u <= 220 for u in PG['updates in 4 passes']), 'about 210 steps')
# 2, 3
hv = h['momentum (sum), steps until within 1% for good']; row('momentum', '1.8', *hv['1.80']); so(max(hv['1.80']) < 90, '1.8 is good'); row('plain', '1.98', '228', '231')
pc = R1['pace']; so([round(100 * f_) for f_ in (min(pc['share that did not move, update 1'][3:]), max(pc['share that did not move, update 1'][3:]))] == [47, 75] and all(max(q_) / min(q_) < 3.1 for q_ in (pc[f'move of the weights with a slope, update {t}'] for t in (10, 100, 200))), 'pace of the tables')
so([R1[f'opt Adam, lr 0.01, only {t}']['learned'] for t in ('[1, 2, 3, 4]', '[9]')] == [30, 0], 'some tables only'); so('0 of 32 runs learned. With tables 1 to 4 only, 30 did' in open(os.path.join(H, '../index.html')).read(), 'some tables only, in Advanced A2')
wk = h['wakes at 3000 and the slope stays']; so([f(v, 2) for v in wk[:3]] == ['3.08', '4.14', '4.83'] and int(np.argmax(wk)) == 11 and f(max(wk), 2) == '6.41', 'after waking'); so(f(.001 / (1 - .999 ** 3000), 5) == '0.00105' and f((.001 / (1 - .999 ** 3000)) ** .5, 5) == '0.03244', '3.08 by hand')
M = cells(S['default']['momentum']); so(len(M) == 8 and all(v['learned'] == 0 for v in M.values()), 'momentum: eight step sizes, none learns')
A, B = np.array(h['Adam a']), np.array(h['Adam b']); fmt = lambda i, d: [f(v, k) for v, k in zip(A[:3, i], d)]
row('slope, a - 2', '-2', '-1.5', f(A[2, 0], 4)); row('m', '-0.2', '-0.33', f(A[2, 1], 5)); row('v', '0.004', '0.006246', f(A[2, 2], 7)); row('m corrected (÷ 0.1, 0.19, 0.271)', *fmt(3, (0, 4, 4))); row('v corrected (÷ 0.001, 0.001999, 0.002997)', *fmt(4, (0, 4, 4)))
row('root of that: the usual size', *fmt(5, (0, 4, 4))); row('average slope ÷ usual size', *[f(-v / .5, k) for v, k in zip(A[:3, 6], (0, 4, 4))]); row('a moves by -0.5 × that', *['+' + f(v, k) for v, k in zip(A[:3, 6], (1, 4, 4))]); row('a is now at', *fmt(7, (1, 4, 4)))
so(np.allclose(A[:3, 7], B[:3, 7], atol=1e-5) and np.allclose(A[:3, 1] / 100, B[:3, 1], rtol=1e-5) and np.allclose(A[:3, 2] / 1e4, B[:3, 2], rtol=1e-5), 'b is a hundredth, a ten-thousandth, the same walk')
p = h['plain']['0.5']; so([f(p[0][i], 2) for i in (1, 2, 3)] == ['1.00', '1.50', '1.75'] and [f(p[1][i], 2) for i in (1, 2, 3)] == ['0.01', '0.02', '0.03'] and f(A[7, 7], 2) == '2.88' and round(100 * p[1][8] / 2) == 4 and f(2 * (1 - .995 ** 40), 2) == '0.36' and near(A[39, 7], 2, .15), 'the step list')
d = np.array(h['Adam, slopes 2, -2, 2']); so(f(d[1, 6], 3) == '0.026' and f(d[1, 3], 3) == '-0.105', 'check yourself'); so(f(h['wakes at 3000: first move over the step size'], 2) == '3.08' and f(.1 / .001 ** .5, 2) == '3.16', 'waking weight'); so(max((1 - .9 ** t) / (1 - .999 ** t) ** .5 for t in range(1, 99)) < 6.575 and f((1 - .9 ** 12) / (1 - .999 ** 12) ** .5, 2) == '6.57', '6.57 at step 12')
so(all(near(v, .01, 5e-5) for v in O['first']['Adam 0.01']['median move of the weights with a slope']) and O['first']['plain 0.1']['median move of the weights with a slope'][0] < 1e-6, 'every table moves by 0.01'); e = O['slopes']['20 x 64, default']; m = e['first update moves a weight by']['Adam 0.01']; so(near(e['slopes'][0], 7e-11, 5e-12) and f(m[0], 6) == '0.000065' and round(m[-2], 3) == .005 and m[-1] > .005, 'twenty layers')
# 4
row('pull added to the slope, Adam(weight_decay=0.1)', '0.001', '0.1'); row('pull taken out of the division, AdamW(weight_decay=0.1)', '0.01', '0.01'); so(f(.1 * .1 / (100 + .01) ** .5, 3) == '0.001', 'through the division')
D = S['default']; so(f(D['AdamW'][D['AdamW']['best']]['held-out'], 3) == '0.317' and f(D['Adam'][D['Adam']['best']]['held-out'], 3) == '0.316' and D['pairs']['AdamW']['lower in'] == 20, 'Adam and AdamW')
# 5
for o in ('plain', 'momentum', 'RMSprop', 'Adam', 'AdamW'):
    a, b = D[o], S['He'][o]; row(o, 'none' if a[a['best']]['learned'] == 0 else a['best'], f(a[a['best']]['held-out'], 3), b['best'], f(b[b['best']]['held-out'], 3))
q = S['He']['pairs']['momentum']; so(f(-q['mean difference'], 3) == '0.008' and q['lower in'] == 20, 'Adam against momentum'); I4 = R1['inboxes 4 to 7']; b4 = I4['best of each, on validation']; so([f(I4[k]['held-out'], 3) for k in b4] == ['0.313', '0.337'] and I4['Adam against momentum']['lower in'] == 27, 'four further inboxes'); from math import comb; so(.02 < sum(comb(32, k) for k in range(22, 33)) / 2 ** 32 < .03, '22 of 32'); so([f(S['He']['Adam'][k]['held-out'], 3) for k in ('0.0003', '0.1')] == ['0.406', '0.462'], 'a wrong step size')
C = O['curves']; a, b = [C[f'Adam {k}, constant, 20 passes'] for k in ('0.01', '0.003')]; so(a['updates'][4] == 80 and [f(x['training loss'][4], 3) for x in (a, b)] == ['0.356', '0.398'], 'after 80 steps')
so(all(v['held-out'] > .475 for o in ('plain', 'momentum') for v in cells(D[o]).values()), 'caption: plain and momentum never clearly below the dashed line'); z = O['curves']; so([f(z[f'Adam {k}, constant, 20 passes']['training loss'][-1], 3) for k in ('0.01', '0.003')] == ['0.246', '0.233'], 'the end of 20 passes'); has('0.246 against 0.233'); so(PG['updates by batch size, inbox 0']['64'] == 212, '212')
# 6
so(f(O['batch']['length of the full slope'], 2) == '0.06' and near(O['batch']['noise']['64'] / O['batch']['length of the full slope'], 4, .1), 'noise is four times the slope')
so(near(h['wobble']['0.5'], 1.08, .005) and near(h['wobble']['0.05'], .30, .005) and f(3.5 ** .5, 2) == '1.87', 'wobble')
for k in ('16', '64', '256', '1024'): x = O['batch'][f'Adam, default, batch {k}']; row(k, f(O['batch']['noise'][k], 2), PG['updates by batch size, inbox 0'][k], x['best'], f(x[x['best']]['held-out'], 3))
LC = []
for k in ('Adam, default', 'Adam, He', 'momentum, He'): q = O['schedules'][k]; c_, l_ = (np.array(q[s_][q[s_]['best']]['held-out of each run']) for s_ in ('cosine', 'linear')); LC.append(int((l_ < c_).sum()))
so(LC == [20, 19, 20], ('linear against cosine, ties', LC)); so([near(1 - .9 ** 12, .718, 5e-4), near(1 - .999 ** 12, .01193, 5e-6), near((1 - .999 ** 12) / (1 - .999 ** 3011), .01255, 5e-6), near((1 - .9 ** 12) / ((1 - .999 ** 12) / (1 - .999 ** 3011)) ** .5, 6.4, .02)] == [True] * 4, 'the twelfth slope'); so(all(v[0] is None or v[0] >= 86 for v in hv.values()), 'no longer step arrives sooner')
# 7
T = lambda n, k: PG[f'schedules, {n} passes'][k]; best = []
for name, k, n in (("He's start, Adam", 'Adam, He', 4), ("He's start, momentum", 'momentum, He', 4), ("PyTorch's start, Adam", 'Adam, default', 4), ("PyTorch's start, Adam", 'Adam, default', 20), ("He's start, momentum", 'momentum, He', 20)):
    c, x = T(n, k + ', constant'), T(n, k + ', cosine'); row(name, n, f(c['held-out'], 3), f(x['held-out'], 3), f"{x['against constant']['lower in']} of 32"); best.append(float(x['best step size']) / float(c['best step size'])); so(.0025 < -x['against constant']['mean difference'] < .0245, 'gain ' + name)
so([b > 3 for b in best] == [False, True, False, True, False] and min(best) == 1, ('peaks', best)); so([T(n_, k_ + ', cosine')['against constant']['lower in'] >= 22 and max(T(n_, k_ + ', cosine')['against constant']['by inbox']) < 0 for k_, n_ in (('Adam, He', 4), ('momentum, He', 4), ('Adam, default', 4), ('Adam, default', 20), ('momentum, He', 20))] == [True, True, False, True, False], 'clear rows, by the rule of section 4'); so([round(50 * (1 + np.cos(np.pi * x))) for x in (0, .25, .5, .75, 1)] == [100, 85, 50, 15, 0], 'cosine shape')
W = O['warmup']['8 x 32, LayerNorm, default']
for pk, wm, a, b in (('0.01', 'none', W['0.01']['0'], I4['opt Adam, lr 0.01, norm True, sched warmup, warm 0']), ('0.01', 'over 100 steps', W['0.01']['100'], I4['opt Adam, lr 0.01, norm True, sched warmup, warm 100']), ('0.001', 'none', W['0.001']['0'], I4['opt Adam, lr 0.001, norm True'])): row(pk, wm, f"{a['learned'] + b['learned']} of 64"); so(a['runs'] == b['runs'] == 32, 'warmup, 32 runs each')
so([R1['LayerNorm, warmup ' + k]['learned'] for k in ('0', '100')] == [11, 24], 'the runs followed in A2'); so(f(10.9 / 10.999 ** .5, 1) == '3.3', 'an odd batch')
w = O['warmup']['8 x 32, default']['0.01']; so(max(abs(w[k]['held-out'] - w['0']['held-out']) for k in w) < .006, 'warmup changes nothing in the network of the puzzle')
# 8 and the end
a, b = np.ones((2, 2)), np.array([[1, -1], [-1, 1.]])
for nm, st_, pr in (('plain', a + .1 * b, 2), ('Adam', np.sign(a + .1 * b), 1), ('Muon', np.eye(2), 1)):
    w_ = -.3 * st_; q = lambda v: '(' + ', '.join(f'{x + 0.:.{pr}f}'.replace('-0.0', '0').replace('0.0', '0') if abs(x) < 1e-9 else f'{x:.{pr}f}' for x in v) + ')'; row(nm, q(w_[0]), q(w_[1]), f'{abs(w_[0] - w_[1]).max():.{pr}f}' if abs(w_[0] - w_[1]).max() > 1e-9 else '0')
MU = O['muon']; so([(*(f(MU[k][o]['held-out, inboxes 4 to 11'], 3) for o in ('Muon', 'AdamW')), MU[k]['Muon against AdamW']['lower in'], MU[k]['Muon against AdamW']['of']) for k in ('default', 'He')] == [('0.287', '0.292', 43, 64), ('0.294', '0.296', 38, 64)] and all(len(MU[k][o]['validation of the 21']) == 21 for k in ('default', 'He') for o in ('Muon', 'AdamW')), 'Muon after an equal search'); has('0.287 against 0.292, lower on six of the eight inboxes', '0.294 against 0.296', 'worse by 0.007 and 0.008'); so([f(q_, 3) for q_ in sorted(MU['He']['Muon against AdamW']['by inbox'])[-2:]] == ['0.007', '0.008'] and f(-MU['He']['Muon against AdamW']['mean difference'], 3) == '0.002' and near(.19 / .1, 1.9, 1e-9) and f((.001999 / .001) ** .5, 1) == '1.4', 'He, the two other inboxes; the second slope'); so([sum(q_ < 0 for q_ in MU[k]['Muon against AdamW']['by inbox']) for k in ('default', 'He')] == [6, 6] and .4 < MU['He']['Muon against AdamW']['mean difference'] / MU['default']['Muon against AdamW']['mean difference'] < .5, 'Muon by inbox')
row('strong', '1', '2', '1 × 2 = 2', '1', '1 ÷ 2 = ½'); row('weak', '0.1', '2', '0.1 × 2 = 0.2', '1', '1 ÷ 2 = ½')
so(np.allclose(a + .1 * b, [[1.1, .9], [.9, 1.1]]) and np.allclose((a + b) / 2, np.eye(2)), 'two patterns'); so(np.allclose(np.linalg.svd(a + .1 * b)[1], [2, .2]), 'singular values 2 and 0.2'); U, _, V = np.linalg.svd(a + .1 * b); so(np.allclose(U @ V, np.eye(2)), 'the table with equal patterns')
x = T(20, 'Adam, default, cosine'); so(f(x['training'], 3) == '0.219' and f(x['held-out'], 3) == '0.286', 'the gap')
# code
src = open(os.path.join(H, 'build_it.py')).read(); got = {k: re.findall(rf'<pre [^>]*data-{k}="\d+">(.*?)</pre>', built, flags=re.S) for k in ('code', 'out')}; strip = lambda t: html.unescape(re.sub(r'<[^>]+>', '', t)).strip()
import torch; torch.set_num_threads(4)
for i, (k, c) in enumerate(re.findall(r'^# --- (\d+)\n(.*?)(?=^# --- |\Z)', src, flags=re.S | re.M)):
    o = io.StringIO()
    with contextlib.redirect_stdout(o): exec(compile(c, 'block ' + k, 'exec'), {})
    so(strip(got['code'][i]) == c.strip(), 'code ' + k); so(strip(got['out'][i]) == o.getvalue().strip(), 'output ' + k); so(not O['blocks'][k]['warnings'], 'no warnings ' + k)
print('problems', bad, done); sys.exit(bad > 0)
