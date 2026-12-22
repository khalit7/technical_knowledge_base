"""The lesson's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/mlf/venv/bin/python -B src/check_numbers.py
1. every "a × b + c = e" chain written in digits on the Reading tab and in Advanced A7 (the lesson's runs) is worked out again, at its printed precision;
2. every table and number of the lesson is compared with out/*.json (compute.py) or worked out here by hand;
3. facts that the text states in words are asserted, and the printed code and output must be the real ones (rerun here).
The Advanced tab has its own checks: recompute.py, signal_prop.py, scaling.py, checks/, check_stages.mjs."""
import contextlib, html, io, json, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(H, '../../src/world'))
built = open(os.path.join(H, '../index.html')).read(); built = built[built.index('id="t-read"'):built.index('id="t-adv"')] + built[built.index('id="s-l8"'):built.index('Provenance and checks</summary>')]
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', built, flags=re.S)
raw = re.sub(r'<sup>(.*?)</sup>', lambda m: '^' + re.sub(r'<[^>]+>', '', m.group(1)), raw)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
clean = lambda t: re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', re.sub(r'[ \u00a0]+', ' ', t).replace('−', '-').replace('’', "'"))
page = clean(plain); load = lambda f: json.load(open(os.path.join(H, 'out', f + '.json'))); SZ, SU, FS, T8, GR, AD, D6, CO, BL, LO, FA, BE, TW, TI, DE, SM, SI, AG, PA, CY, SF, DR, LI, S64, AK, RC, NO, LT, CE, DV, CR, L2, BA, D2 = map(load, ('sizes', 'sums', 'firststep', 'tanh8', 'grid', 'adam', 'deep60', 'control', 'blocks', 'looks', 'failures', 'bends', 'two', 'ties', 'depths', 'smaller', 'sixty', 'again', 'pattern', 'company', 'safety', 'draws', 'lists', 'safety64', 'alike', 'recover', 'norms', 'late', 'centred', 'divisor', 'course', 'late2', 'balance', 'divisor2'))
bad = 0; done = dict(chains=0, rows=0, facts=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?\)?'; expr = rf'\(?{num}(?: [×÷+-] {num})+\)?(?: [×÷+-] {num})*'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/√-])({expr}) = (-?\d+(?:\.\d+)?)(?!\d|\.\d| [×÷]|/|%|\^)', line):
        if line[:m.start()].rstrip()[-1:] in ('×', '÷', '+', '-', '/') or m.group(1).count('(') != m.group(1).count(')'): continue
        v = eval(m.group(1).replace('×', '*').replace('÷', '/')); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - float(m.group(2))) > .5 * 10 ** -d + 1e-9 + (.0006 if d else 0): fail('ARITHMETIC', m.group(0), 'is', v)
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


f = lambda v, d: f'{v:.{d}f}'; g = lambda v, k: f'{v:.{k}g}'; rms = lambda a: float(np.sqrt(np.mean(np.square(a)))); near = lambda a, b, t=5e-3: abs(a - b) <= t; P = lambda *a: f'({", ".join(a)})'
size = lambda k: SZ[k]['size after each layer (or block)']; A20, A60 = AD['20 layers']['cells'], AD['60 layers']['cells']; PL = GR['plain steps 0.03']['cells']; RUNS = 'runs: inbox, start, right, loss, training loss, share loss, share right'
# the puzzle
so(all(f(100 * p, 0) == '21' for r in SZ['plain, 0.01, after training'] for p in r['lowest and highest probability it gives']) and all(np.ptp(r['lowest and highest probability it gives']) < 1e-4 for r in SZ['plain, 0.01, after training']), 'one probability, 21%'); so(f(100 * PL['plain, 0.01']['right'], 1) == '81.5' == f(100 * PL['plain, 0.01']['always the share: loss, right'][1], 1), '81.5%'); has('right for 81.5%')
# 1
M = np.array([[1, 1], [1, -1.]]); X = np.array([2., 1])
for w, name, cells in ((1, '1 and -1', [('3', '1'), ('4', '2'), ('6', '2')]), (.1, '0.1 and -0.1', [('0.3', '0.1'), ('0.04', '0.02'), ('0.006', '0.002')]), (.5 ** .5, '0.707 and -0.707', [('2.12', '0.71'), ('2', '1'), ('2.12', '0.71')])):
    v = X
    for c in cells: v = w * M @ v; so((v > 0).all() and all(near(float(a), b) for a, b in zip(c, v)), f'layer of {name}: {v}')
    row(name, *[P(*c) for c in cells], g(rms(v), 3))
so(near(rms(X), 1.58) and near(rms([3, 1]), 2.24), 'sizes 1.58 and 2.24')
z = size('plain, 0.01'); row('0.01', f(z[0], 3), f(z[1], 5), f'{z[9]:.15f}', '3 × 10^-26'); so(g(z[19], 1) == '3e-26' and f'{z[9]:.1e}' == '8.7e-14', 'small start')
z = size('plain, He'); row('0.177', *[f(z[i - 1], 2) for i in (1, 2, 10, 20)]); z = size('plain, 1'); row('1', f(z[0], 1), f(z[1], 1), f'{z[9] / 1e6:.1f} million', '3 × 10^14'); so(g(z[19], 1) == '3e+14', 'large start'); so(near((2 / 6) ** .5, .577), 'first layer: He for 6 inputs')
s = SZ['plain, 0.01']['slopes of each table']; so(np.exp(np.mean(np.log(s[:-1]))) / 5e-28 > .8 and np.exp(np.mean(np.log(s[:-1]))) / 5e-28 < 1.3 and f(SZ['plain, 0.01']['slope of the last base'], 2) == '0.33', 'slopes 5e-28, last base 0.33'); so(1e26 < .01 / (.03 * 5e-28) < 2e27, 'steps needed'); so(3e14 < SZ['plain, 1']['score size, first loss (median)'][0] < 3e15 and PL['plain, 1']['overflowed'] == 32, 'large start: scores and overflow')
# 2
S = [3 + 4, 3 - 4, -3 + 4, -3 - 4]; so(np.mean(np.square(S)) == 25 and near(rms([3, 4]), 3.54) and near(2 ** .5 * rms([3, 4]), 5), 'four sums'); has('9 + 16 + 24', '9 + 16 - 24')
fac = lambda k: (size(k)[-1] / size(k)[0]) ** (1 / 19); row('0.01', '0.08', f(fac('plain, 0.01'), 3)); row('1', '8', f(fac('plain, 1'), 1)); row('0.177', f(8 * 2 ** .5 / 8, 2), f(fac('plain, He'), 2)); so(all(near(a / b, 1, .01) for a, b in zip(SU['size'], SU['by the rule'])), 'sums follow the rule')
# 3
so(near(rms([7, 0, 1, 0]), 3.54), 'after ReLU 3.54'); row('after ReLU', '7', '0', '1', '0', '50 ÷ 4 = 12.5', '3.54')
row('Xavier, √(1/n)', *[f(n ** -.5, 3) for n in (64, 512, 4096)]); row('He, √(2/n)', *[f((2 / n) ** .5 + 1e-9, 3) for n in (64, 512, 4096)])
for n, k, sd, fc in (('small', '0.01', '0.01', '0.06'), ('Xavier', 'Xavier', '0.125', '0.7'), ('He', 'He', '0.177', '1'), ('large', '1', '1', '5.6')): row(n, sd, fc, f"{PL['plain, ' + k]['learned']} of 32"); so(near(fac('plain, ' + k), float(fc), .02), 'factor ' + n)
so(.7 ** 20 < .001 and near(32 ** .5 * .5 ** .5, 4), 'twenty times 0.7; the Math course tables'); so(f(PL['plain, He']['always the share: loss, right'][0], 3) == '0.480', 'share loss')
# 4
so(near((1 / 192) ** .5, .072, 5e-4) and near(8 * (1 / 192) ** .5, .58) and near((1 / 6) ** .5, .41), 'default start')
for n, k in (("PyTorch's default, tanh", 'tanh, default'), ('Xavier, tanh', 'tanh, Xavier')): v = T8[k]; q = v['spread over messages by layer, before training']; row(n, *[f(q[i - 1], 3) for i in (1, 2, 4, 8)], *())
so(T8['Xavier better than default, same inbox and start number'] == 32 and f(T8['ReLU, default']['spread over messages by layer, before training'][7], 4) == '0.0005' and f(T8['ReLU, default']['right, loss, training right, training loss'][1], 3) == '0.283' and f(T8['ReLU, He']['right, loss, training right, training loss'][1], 3) == '0.307', 'eight layers')
L7 = json.load(open(os.path.join(H, '../../activation_functions/src/out/deep_starts.json')))['trained']; so([f(L7[k]['held-out loss'], 3) for k in ('sigmoid, eight layers', 'tanh, eight layers', 'ReLU, eight layers')] == ['0.371', '0.342', '0.283'], "lesson 7's settled numbers")
D = lambda H, o: DE[f'{H} layers, {o}']['cells'] if H not in (20, 60) else {('0.03', 20): PL, ('0.03', 60): D6['plain steps 0.03']['cells'], ('adam', 20): A20, ('adam', 60): A60}[o, H]
for h_ in (5, 10, 20, 30, 60): row(str(h_), *[D(h_, o)[f'plain, {s}']['learned'] for o in ('0.03', 'adam') for s in ('default', 'He')])
for n in ('sigmoid', 'tanh', 'ReLU'): b = {**BE, **{f'tanh, {s}, adam': T8[f'tanh, {s}']['right, loss, training right, training loss'][1] for s in ('default', 'Xavier')}}; row(n, f(b[f'{n}, default, adam'], 3), f(b[f'{n}, Xavier, adam'], 3))
so(f(BE['ReLU, default, 0.1'], 3) == '0.377' and f(BE['ReLU, Xavier, 0.1'], 3) == '0.282', 'momentum'); so([f(LO['tanh 64, Xavier: size, difference by layer'][i][0], 2) for i in (0, 3, 7, 19)] == ['0.59', '0.35', '0.25', '0.15'], 'tanh fades slowly'); so(f((2 / 38) ** .5, 3) == '0.229' and f(18 ** -.5, 3) == '0.236' and f((2 / 64) ** .5, 3) == '0.177' and f(96 ** -.5, 3) == '0.102', 'the first table'); so(A20['plain, 0.01']['learned'] == 0, 'Adam and 0.01')
# 5
v = np.array([1, 7, 9, 15.]); ln = lambda v: (v - v.mean()) / v.std(); so(np.allclose(ln(v), [-1.4, -.2, .2, 1.4]) and np.allclose(ln(v / 100), ln(v)) and [f(x, 2) for x in v / rms(v)] == ['0.11', '0.74', '0.95', '1.59'] and near(rms(v), 9.43), 'LayerNorm by hand'); has('0.11, 0.74, 0.95 and 1.59', '-1.4, -0.2, 0.2, 1.4')
so(all(.68 < x < .73 for k in ('0.01', 'He') for x in size(f'LayerNorm, {k}')), 'size 0.7 at every layer'); a, b = PA['0.01'], PA['He']; ch = 'change of layer 10, relative (median)'; row('measured: first plain step, layer 10 of 20', f'{100 * a[ch]:.0f}%', f'{100 * b[ch]:.1f}%')
T100 = LI['from 0.01, 100 draws: before, all, one pattern, the rest, random']
for i, n in enumerate(('nothing (before the step)', 'all of it', 'only its one pattern', 'all but the pattern', 'a random change of the same size')): row(n, f(T100[i], 7 if i in (1, 2) else 2))
so(f(T100[4], 2) == '0.14' and [f(b['median'][i], 2) for i in (0, 1)] == ['0.11', '0.10'] and all([round(100 * L[k][0]) for k in ('2', '5', '10', '15')] == [53, 85, 97, 100] and f(L['10'][3], 2) == '0.86' and [round(100 * L['10'][k]) for k in (1, 2, 4, 5)] == [87, 35, 38, 89] for L in (LI['0.01'], LI['He'])), 'why one pattern')
u = .00002 / .0001, .00002 / .00177; row('1% of it', '0.0001', '0.00177'); row('slope: 0.00002 divided by that', f(u[0], 1), f(u[1], 4)); row('plain step: 0.03 × slope', f(.03 * u[0], 3), f(.03 * u[1], 5)); row('the step next to the weight', '60%', f'{100 * .03 * u[1] / .177:.2f}%')
q = np.array([[1, 2], [7, 14], [9, 18], [15, 30.]]); so(np.allclose(ln(q[:, 0]), ln(q[:, 1])), 'the pattern by hand'); has('gets 1, 7, 9, 15', 'gets 2, 14, 18, 30', '(7, 14), (9, 18) and (15, 30)', 'divides A by 5 and B by 10'); so([list(q @ e) for e in ((1, 0), (0, 1))] == [[1, 7, 9, 15], [2, 14, 18, 30]] and (q[:, 0].std(), q[:, 1].std()) == (5, 10), 'messages A and B'); has('63%'); k = 'one pattern, share of the change of layer 10 (median, smallest)'; so([round(100 * x) for x in a[k]] == [97, 82] == [round(100 * x) for x in b[k]], '97%, lowest 82%')
c = lambda k: next(iter(CO[k]['cells'].values()))['learned']; so(c('0.01') == 0 and c('He') == 29, 'LayerNorm: 0 and 29 learn'); has('with every table from He 29 did'); so(c('0.01, hidden steps divided') == 28 and c('He, hidden steps multiplied') == 0 and round(CO['factor']) == 312 and near(CO['factor'] ** .5, 17.7, .05) and near(a[ch] / b[ch], 313, 3) and near(17.7 ** 2, 313, .5) and A20['LayerNorm, 0.01']['learned'] == PL['LayerNorm, 0.01']['learned'] == 0, 'LayerNorm control')
# 6
w = np.array([9, 15, 17, 23.]); row('1, 7, 9, 15', '8', '5', '0.2'); row('9, 15, 17, 23', '16', '5', '-1.4'); so(w.mean() == 16 and w.std() == 5 and np.allclose(ln(w)[0], -1.4) and np.allclose(ln(np.array([3, 11.])), [-1, 1]) and np.allclose(ln(np.array([3, 3.1])), [-1, 1]), 'BatchNorm by hand')
# 7
x, r = X, []
for i in range(3): x = x + .1 * M @ x; r.append(x)
so(np.allclose(r[0], [2.3, 1.1]) and np.allclose(r[1], [2.64, 1.22]) and np.allclose(r[2], [3.026, 1.362]) and np.allclose(.1 * M @ r[1], [.386, .142]), 'residual by hand'); row('with it, x + f(x)', '(2, 1)', '(2.3, 1.1)', '(2.64, 1.22)', '(3.03, 1.36)'); so(near(1.1 ** 20, 6.7, .05), '1.1 to the 20')
q, n_ = size('shortcut, He'), size('shortcut + LayerNorm, He'); so(round(DR['shortcut']['root of the average square']) == 341 and round(DR['shortcut']['median']) == 314 and near((2 * 3 ** 10) ** .5 * DR['size of the clues'], 340, 1) and round(2 * 3 ** 10, -3) == 118000 and near(DR['plain']['median'], .73) and f(n_[-1], 1) == '4.6' and near(22 ** .5, 4.7, .05), 'sizes with shortcuts')
# 8
six = {k: (A60 | SI['60 layers, 0.01']['cells'])[k] for k in A60 | SI['60 layers, 0.01']['cells']}; NM = (('plain', 'plain'), ('LayerNorm', 'LayerNorm'), ('BatchNorm', 'BatchNorm'), ('shortcut', 'shortcut'), ('shortcut and LayerNorm', 'shortcut + LayerNorm')); ST = ('0.01', 'default', 'He')
WORD = {'plain': ('size', '', ''), 'LayerNorm': ('step, with the norm', 'step, with the norm', ''), 'BatchNorm': ('',) * 3, 'shortcut': ('', '', 'size'), 'shortcut + LayerNorm': ('',) * 3}; so([k for k in ('plain, 0.01', 'plain, default', 'plain, He', 'LayerNorm, He', 'BatchNorm, 0.01', 'BatchNorm, default', 'BatchNorm, He', 'shortcut, 0.01', 'shortcut, default', 'shortcut, He') if six[k]['learned'] >= 20] == ['plain, He', 'shortcut, 0.01', 'shortcut, default'], 'sixty layers'); has(f"{S64['learned']} of 32 learn")
for n, k in NM:
    L = [(A20[f'{k}, {s_}']['learned'], six[f'{k}, {s_}']['learned']) for s_ in ST]; row(n, *[l[0] for l in L], *[l[1] for l in L]); so(all(x >= 20 or x <= 5 for l in L for x in l), 'learns or not is clear')
    row(n, *[f"{l[0]} {'learns' if l[0] >= 20 else w_}" for l, w_ in zip(L, WORD[k])])
for n, k in NM:
    row(n, *['huge' if (t is six and (k, s_) == ('shortcut', 'He')) else f(t[f'{k}, {s_}']['loss'], 3) for t in (A20, six) for s_ in ST])
    l = [PL[f'{k}, {s_}']['learned'] for s_ in ST]; row(n, *(l if n != 'shortcut' else ['32 (barely: 0.440)', 32, '0 (too big for the computer)'])); so(all(t[f'{k}, {s_}']['runs'] == 32 for t in (A20, PL, six) for s_ in ST), '32 runs a cell')
m = {k: next(iter(v['cells'].values())) for k, v in SM.items() if k != 'torch'}; so([v['learned'] for v in m.values()] == [30, 27, 28, 28, 0, 0, 32] and f(next(iter(m.values()))['loss'], 3) == '0.378' and near(6 ** .5, 2.45), 'smaller steps'); so(min(LO['shortcut, He, 60 layers: loss from the scores, 8 runs']) > 1000, 'huge')
q = LO['60 layers, BatchNorm, He']['slope over weight by table']; so(near(q[1], 440, 10) and f(q[-2], 2) == '0.02', 'BatchNorm slopes'); c = LO['first steps, plain, 0.01']['median'][1]; d = LO['first steps, adam, 0.01']['median'][2]; so(round(100 * c[3]) == 97 and round(100 * d[0]) == 38 and d[1] < 1e-6 and round(100 * LO['first steps, adam, He']['median'][2][0]) == 2, 'one pattern; Adam')
so(f"{SZ['plain, default']['spread over messages'][19]:.0e}" == '8e-09', 'default: difference at layer 20'); has('0.000000008'); so(f(TW['2x32 lesson 7'], 3) == '0.276' and f(TW['20 shortcut + LayerNorm lesson 7'], 3) == '0.272', 'two against twenty'); r18 = [x for x in FA['runs'] if x[0][2] == 18]; r6 = [x for x in FA['runs'] if x[0][2] == 6]; F6 = [x[0][:2] for x in r6 if x[4] - x[3] < .03]; so(len(F6) == 4 and {a for a, _ in F6} == {1} and all(x[3] > .48 for x in r6 if x[0][:2] in F6) and sum(x[4] - x[3] >= .03 for x in r18 if x[0][:2] in F6) == 3, 'the four failures')
so(PL['shortcut, 0.01']['learned'] == 32 and f(PL['shortcut, 0.01']['loss'], 3) == '0.440' and PL['shortcut, He']['overflowed'] == 32, 'plain steps, shortcut'); R = AD['20 layers'][RUNS]; d = np.array([p[3] - q[3] for p, q in zip(R['plain, He'], R['shortcut, default'])]); so((d > 0).sum() == 31, 'shortcut against plain He')
W2 = lambda a, b: (sum(p[3] < q[3] for p, q in zip(R[a], R[b])), sum(q[3] - p[3] for p, q in zip(R[a], R[b])) / 32)  # a better than b in how many pairs, by how much
so(W2('shortcut, default', 'plain, default')[0] == 31 and f(W2('shortcut, default', 'plain, default')[1], 3) == '0.021' and W2('plain, default', 'plain, He')[0] == 26 and W2('plain, He', 'LayerNorm, He')[0] == 26 and W2('plain, He', 'BatchNorm, He')[0] == 32 and W2('shortcut + LayerNorm, default', 'shortcut, default')[0] == 15, 'pairs of section 8'); so(sum(a < b for a, b in zip(T8['ReLU, default']['loss of each run'], T8['ReLU, He']['loss of each run'])) == 32, 'ReLU pairs')

# round 2
l_ = lambda J, k: next(iter(next(v for q, v in J.items() if q.startswith(k))['cells'].values())); so([l_(SF, f'{h_} layers')['learned'] for h_ in (20, 30, 40, 60)] == [32, 31, 24, 4] and [f'{SF["slopes of the hidden tables, geometric mean"][x]:.0e}' for x in ('20', '30', '40')] == ['2e-07', '2e-09', '2e-11'], 'the safety number'); row('runs that learned, safety number 10^-8 (PyTorch\'s)', *[D(h_, 'adam')['plain, default']['learned'] for h_ in (20, 30, 40, 60)]); row('runs that learned, 10^-20', 32, 31, 24, 4)
so([l_(AG, 'plain, 5 layers, step ' + x)['learned'] for x in ('0.03, 40', '0.3, 6')] == [31, 26], 'five layers, slow'); so([f(CY[f'{x} layers'], 2) for x in (5, 10, 20, 60)] == ['0.52', '0.87', '1.34', '1.41'], 'company'); has('0.52, 0.87, 1.34 and 1.41')
AL = {**{k: v for k, v in SM.items() if k != 'torch'}, **{k: v for k, v in AG.items() if k != 'torch'}}
for n, by, key in (('default, 20', '2.45', 'default, 20 layers|0.408'), ('default, 60', '2.45', 'default, 60 layers|0.408'), ('default, 60', '24.5', 'default, 60 layers|0.0408'), ('default, 60', '245', 'default, 60 layers|0.00408'), ('He, 60', '10', 'He, 60 layers|0.1'), ('He, 60', '100', 'He, 60 layers|0.01'), ('0.01, 60', '177', '0.01, 60 layers|0.00566'), ('0.01, 60', '1770', '0.01, 60 layers|0.000566')):
    p_, x_ = key.split('|'); V = [next(iter(v['cells'].values())) for k, v in AL.items() if k.startswith('LayerNorm, ' + p_) and re.search(r'hidden steps x ' + re.escape(x_) + '(,|$)', k)]; row(n, by, ', '.join(str(v['learned']) for v in V), ', '.join(f(v['loss'], 2) for v in V))
so(near(.41 ** 20, 2e-8, 3e-9) and near((1 / 6) ** 30 / 5e-24, 1, .12) and f(size('plain, default')[19], 3) == '0.056' and TI['pairs'] == 96 and TI['the norm better'] == 40 and f(TI['norm minus none, mean'], 3) == '0.003', 'default at 20 and 60 layers; the norm beside the shortcut')

# round 4
fz = lambda v: f(abs(v), 2); row('with ReLU', *[fz(v) for v in AK['ReLU']]); row('with tanh, or without a bend', *[fz(v) for v in AK['tanh']]); so([fz(v) for v in AK['no bend']] == ['0.00'] * 6, 'no bend'); q = lambda k: (RC[k]['before'], RC[k]['after each pass'][-1])
(a, b), (c_, d) = q('0.01, plain'), q('0.01, adam'); so(f(b[0], 4) == '0.0005' and f(a[1], 3) == '0.009' and f(b[1], 6) == '0.000003' and 3000 < a[1] / b[1] < 4000 and f(d[0], 7) == '0.0000002' and 5e-12 < d[1] < 6e-12 and [f(q(f'He, {o}')[1][0], 2) for o in ('plain', 'adam')] == ['0.25', '0.30'], 'no recovery')
V = [NO[f'{k}, adam']['median'][2] for k in ('LayerNorm', 'centred LayerNorm', 'BatchNorm')]; row('difference at layer 20', f(V[0][1], 7), f(V[1][1], 2), f(V[2][1], 2)); row('likeness of the lists into layer 20', *[f(v[3], 2) for v in V]); row('one pattern in the change of layer 20', *[f'{100 * v[5]:.0f}%' for v in V]); so([round(100 * V[i][6]) for i in (0, 2)] == [38, 39], 'change of layer 10')
for s_ in ('0.01', 'He'): row(f'runs that learned, from {s_}', A20[f'LayerNorm, {s_}']['learned'], CE['20 layers, Adam']['cells'][f'centred LayerNorm, {s_}']['learned'], A20[f'BatchNorm, {s_}']['learned'])
so([LT[f'{n} passes']['cells']['shortcut, He']['learned'] for n in (6, 20, 60)] == [0, 2, 18], 'the shortcut from He, longer')

# round 5
dv = lambda k, s_: DV['Adam']['cells'][f'{k}, {s_}']['learned']
for n, k, J in (('LayerNorm', 'LayerNorm', 0), ('LayerNorm, one divisor for all messages', 'shared divisor', 1), ('LayerNorm, centred', 'centred LayerNorm', 1), ('LayerNorm, centred, one divisor for all', 'centred, shared divisor', 1), ('BatchNorm', 'BatchNorm', 0), ('BatchNorm, then each message divided by its size', 'BatchNorm, then a divisor per message', 1)): row(n, *[dv(k, s_) if J else A20[f'{k}, {s_}']['learned'] for s_ in ST])
so([dv('shared divisor', s_) for s_ in ST] == [32] * 3 and dv('BatchNorm, then a divisor per message', '0.01') == 12 and A20['BatchNorm, 0.01']['learned'] == 21 and DV['plain steps']['cells']['shared divisor, 0.01']['learned'] == 31 and l_({'x': DV['LayerNorm, steps 10 times smaller, Adam']}, 'x')['learned'] == 32 and all(v['learned'] == 32 for v in DV['shared divisor, fresh starts, Adam']['cells'].values()), 'the divisor per message')
so(f(CR['plain'][3][0], 1) == '0.1' and f(CR['plain'][0][0], 8) == '0.00000001' and CR['steps in six passes'] == 390 and f(100 * .001 / 192 ** -.5, 1) == '1.4' and f(100 * .001 / (2 / 64) ** .5, 1) == '0.6', 'the course of training; steps next to weights')
q = L2['1,000 draws: scores, first loss']; so(90 < q['median'][1] < 115 and 300 < q['median'][0] < 360 and near(2 ** .5 * 340, 481, 1) and [L2[f'{a} passes, starts {b}']['cells']['shortcut, He']['learned'] <= 8 for a in (20,) for b in ('8 to 15', '16 to 23')] == [True] * 2, 'first loss; a few after 20 passes')

# final polish: the pulls of urgent and not urgent messages
q = BA['0.03, 0.01, last table He']; I_ = [BA['steps'].index(n) for n in (0, 1, 10, 100, 390)]
for n, k, d in (('probability given, average',) * 2 + (2,), ('last base: pull of the urgent', 'pull of the urgent on the last base', 3), ('last base: pull of the others', 'pull of the not urgent on it', 3), ('last table: pull of the urgent', 'pull of the urgent on the last table (size)', 3), ('last table: pull of the others', 'pull of the not urgent on it (size)', 3), ('last table: what is left of both', 'size of their sum: slope of the last table', 3)): row(n, *[f(q[k][i], d) for i in I_])
a_, b_ = BA['0.03, 0.01'], BA['adam, 0.01, last table He']; C_ = 'change of layer 10 since the start, relative'; so([f(q[k][6], 3) for k in ('pull of the urgent on the last base', 'pull of the not urgent on it')] == ['-0.148', '0.148'] and [f(b_[k][-1], 3) for k in ('pull of the urgent on the last base', 'pull of the not urgent on it')] == ['-0.149', '0.149'] and round(100 * a_[C_][1]) == 3 and [f(a_['difference at layer 20'][i], 3) for i in (1, 5)] == ['0.006', '0.002'] and f(q['probability given, average'][6], 2) == '0.18' and f(100 * q['share of urgent'][0], 1) == '18.2' and q['runs'] == 32, 'the pulls'); so([v['learned'] for v in D2['plain steps, last table He']['cells'].values()] == [30, 0], 'one divisor, plain steps'); has('large steps from 0.01, 30 of 32 learn', '30, and 31 if', 'are -0.148 and 0.148')

# the figures' data
fig = json.loads(re.search(r'window\.IND=(.*);', open(os.path.join(H, 'parts/22_js_in_data.js')).read()).group(1)); so(fig['learned']['20'] == {k: v['learned'] for k, v in A20.items()} and fig['learned']['60'] == {k: v['learned'] for k, v in six.items()} and all(sum(u <= fig['share'] - .03 for u in fig['dots']['20'][k]) - v['learned'] in range(-6, 7) for k, v in A20.items()), 'dots')
# BatchNorm in use follows from the averages it printed
o = BL['b3']['out']; m, v = map(float, re.search(r'kept: (\S+) (\S+)', o).groups()); u = float(re.search(r'in use: +(\S+)', o).group(1)); so(near(u, (9 - m) / v ** .5, 1e-3) and near(m, .8, 1e-6) and near(v, .9 + .1 * 100 / 3, 1e-3) and f(u, 2) == '3.99', 'BatchNorm in use')
# the printed code
import torch; torch.set_num_threads(4)  # one loss changes by 0.001 with the number of threads
text = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', built, flags=re.S))); space = {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    if out.getvalue() != BL[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (c.strip(), out.getvalue().strip()):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
print(done, 'problems', bad); sys.exit(1 if bad else 0)
