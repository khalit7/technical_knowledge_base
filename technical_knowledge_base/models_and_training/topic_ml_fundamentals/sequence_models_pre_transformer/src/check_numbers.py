"""The lesson's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 ~/kb_data/mlf/venv/bin/python -B src/check_numbers.py
1. every "a × b + c = e" chain written in digits in the lesson and in Advanced A11 is worked out again, at its printed precision;
2. every table and number of the lesson is compared with out/*.json (compute.py) or worked out here by hand;
3. the printed code and its output are the real ones (run again here).
The older part of the Advanced tab has its own checks: recompute.py, check_cells.py, check_page.mjs, check_stages.mjs."""
import contextlib, html, io, json, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(H, '../../src/world'))
full = open(os.path.join(H, '../index.html')).read(); built = full[full.index('id="t-read"'):full.index('id="t-adv"')] + full[full.index('id="sm-runs"'):full.index('id="t-vec"')]
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', built, flags=re.S); raw = re.sub(r'<sup>(.*?)</sup>', lambda m: '^' + re.sub(r'<[^>]+>', '', m.group(1)), raw)
clean = lambda t: re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', re.sub(r'[ \u00a0]+', ' ', html.unescape(t)).replace('−', '-').replace('’', "'"))
page = clean(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
tables = [[[clean(re.sub(r'<[^>]+>', '', c)).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', t, flags=re.S)] for t in re.findall(r'<table.*?</table>', raw, flags=re.S)]
J = lambda f: json.load(open(os.path.join(H, 'out', f + '.json'))); W, M, FAR, HO, SL, OR, WE, DI, CO, FA, BL = map(J, ('words', 'memory', 'far', 'hold', 'slopes', 'order', 'weights', 'digits', 'copying', 'falling', 'blocks'))
bad = 0; done = dict(chains=0, rows=0, facts=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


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


num = r'\(?-?\d+(?:\.\d+)?\)?'; expr = rf'\(?{num}(?: [×÷+-] {num})+\)?(?: [×÷+-] {num})*'
for l in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/√-])({expr}) = (-?\d+(?:\.\d+)?)(?!\d|\.\d| [×÷]|/|%|\^| million)', l):
        if l[:m.start()].rstrip()[-1:] in ('×', '÷', '+', '-', '/') or m.group(1).count('(') != m.group(1).count(')'): continue
        v = eval(m.group(1).replace('×', '*').replace('÷', '/')); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - float(m.group(2))) > .5 * 10 ** -d + 1e-9 + (.0011 if d else 0): fail('ARITHMETIC', m.group(0), 'is', v)
f = lambda v, d: f'{v + 1e-9:.{d}f}'; gm = lambda a: float(np.exp(np.log(a).mean())); ran = lambda a, d=3: f'{f(min(a), d)} to {f(max(a), d)}'; near = lambda a, b, t=5.1e-4: abs(a - b) <= t; e10 = lambda v, k=0: f'{v:.{k}e}'.replace('e-0', ' × 10^-').replace('e-', ' × 10^-').replace('e+00', '')
learned = lambda R: sum(r[0] > .98 for r in R)
from compute import chosen, SEARCH      # the step size chosen on validation; test accuracy is the second number of a run
got = lambda n, k: sum(r[1] >= .99 for r in chosen(n, k)[1])
# 1
A = {k: [r[0] for r in W['runs'][k]] for k in W['runs']}; row('words', '0.675', f(np.mean(A['counts']), 3), ran(A['counts'])); row('neighbours', '0.90', f(np.mean(A['neighbours']), 3), ran(A['neighbours'])); so(W['vocabulary'] == 150 and round(150 ** 3 / 1e6, 1) == 3.4, '150 words, 3.4 million')
from words import TWINS, make_messages, named_pairs
S = [m['kind'] for m in make_messages(40000, seed=5)]; so(all(abs(S.count(k) / 40000 - v) < .01 for k, v in (('easy', .35), ('twin', .45), ('history', .20))) and len(TWINS) == 7, 'shares of the kinds, seven twins')
g2 = lambda t, n: sorted(tuple(t.split()[i:i + n]) for i in range(len(t.split()) - n + 1)); a, b = named_pairs()[-1]; so(a == 'so far , sent , found , checked , lost , that is all' and g2(a, 2) == g2(b, 2) and g2(a, 3) != g2(b, 3) and all(g2(x, 1) == g2(y, 1) and g2(x, 2) != g2(y, 2) for x, y in named_pairs()[:-1]), 'counts, neighbours and runs of three on the named pairs')
# 3
def run(t):
    h, r = 0., []
    for w in t.split(): h = np.tanh(2 * h + {'urgent': 1, 'question': -1}.get(w, 0)); r.append(h)
    return r
so(all(near(x, y) for x, y in zip(run('it is urgent , not a question'), (0, 0, .762, .909, .949, .956, .722))) and all(near(x, y) for x, y in zip(run('it is a question , not urgent'), (0, 0, 0, -.762, -.909, -.949, -.715))), 'the two lanes')
c = run('it is not urgent , it is a question'); so(all(near(x, y) for x, y in zip(c[3:], (.762, .909, .949, .956, .957, .723))), f'check yourself {c}'); has('0.722 and -0.715', 'leaves 0.723')
so(all(r[0] == 1 for r in W['runs']['RNN'] + W['runs']['LSTM']) and all(.47 < i[0] < .53 for i in W['info']), 'recurrent networks right on all, half new texts'); so(16 * 32 + 32 * 32 + 64 == 1600, '1600 weights')
# 4
h = 1.
for _ in range(200): h = np.tanh(2 * h)
F_ = 2 * (1 - h * h); so(near(h, .9575, 6e-5) and near(np.tanh(1.935), .9591, 6e-5) and near(F_, .166) and near(F_ ** 3, .0046, 6e-5) and 6.5e-32 < F_ ** 40 < 7.5e-32 and 1e12 < 2. ** 40 < 1.2e12, 'the flat place'); so(near(h * h, .9168, 6e-5) and near(1 - h * h, .0832, 6e-5), '1 - tanh squared')
P = M['plain']; TY = {'20': '6 × 10^-7', '40': '7 × 10^-13', '80': '8 × 10^-25'}
for n in ('20', '40', '80', '200'):
    v = gm([r[1] for r in P[n]]) if n in P else gm([r[3][0] for r in chosen(int(n), 'plain')[1]]); t = next(r[1] for t in tables for r in t if len(r) == 3 and r[0] == n and '×' in r[1]); so(near(v / float(t.replace(' × 10^', 'e')), 1, .15) and TY.get(n, t) == t, f'typical slope at {n}: {v}'); row(n, t, got(int(n), 'plain'))
so(all(len(R[str(lr)]) == 10 for n in (20, 40, 80, 200) for R in J(f'search_{n}')['runs'].values() for lr in (.0003, .001, .003, .005)), 'the same four tries for every network'); so(near((1 / 3) ** .5, .58, .005), 'sd of the start times root n')
pre = [r[3][-2] for r in chosen(40, 'plain')[1] if r[1] >= .99]; so(3.5e-4 < min(pre) < 4.5e-4, f'grown before learning: {min(pre)}'); has('grown to 0.0004 or more', 'with 0.001, 9 of 10 runs learned; with 0.005, 3 of 10', 'and 6 of 10 runs learned.', 'about 0.83 of the slope', 'about 0.63 is left')
S4 = {n: J(f'search_{n}')['runs'] for n in (40, 80, 200)}; ok = lambda R: sum(r[1] >= .99 for r in R); so([ok(S4[40]['plain'][a]) for a in ('0.001', '0.005')] == [9, 3] and ok(S4[200]['LSTM, keep 0.98']['0.005']) == 2 and chosen(200, 'LSTM, keep 0.98')[0] == '0.001' and all(ok(R) == 0 for n in (80, 200) for R in S4[n]['plain'].values()), 'the search in words')
I_ = {n: gm([r[3][0] for r in S4[n]['plain, identity start']['0.0003']]) for n in (40, 80)}; so(near(I_[40] ** (1 / 40), .84, .01) and near(I_[80] ** (1 / 80), .84, .01) and near(I_[80], 4.4e-7, 1e-8) and near(gm([r[1] for r in J('roads')['LSTM, PyTorch']]) ** (1 / 40), .63, .005) and got(80, 'plain, identity start') == 6, f'identity start {I_}')
U = [r[0] for v in P.values() for r in v]; so(all(u == 1 or .465 <= u <= .535 for u in U), 'all right or a coin'); so(near(SL['plain']['geometric mean'][0] ** (1 / 40), .5, .01), 'half per word')
so(all(v == 1 for r in HO['runs'] for v in r) and {40, 80, 200, 1000} <= set(HO['fillers asked']), 'holds')
# 5
for k, name in (('plain', 'plain (section 4)'), ('LSTM, PyTorch', "LSTM, keeps about 0.5 (PyTorch's start)"), ('LSTM, keep 0.73', 'LSTM, keeps about 0.73'), ('LSTM, keep 0.98', 'LSTM, keeps about 0.98'), ('plain, identity start', 'plain, identity start')): row(name, *[got(n, k) for n in (20, 40, 80, 200)], f'''{np.median([r[2] for r in J('search_40')['runs'][k]['0.001'] if r[1] >= .99]):.0f}''')
sg = lambda z: 1 / (1 + np.exp(-z)); so(near(sg(4), .98, 5e-3) and near(sg(1), .73, 5e-3) and near(sg(-4), .02, 5e-3) and near(.98 ** 40, .45, 5e-3) and 2.9e-6 < .73 ** 40 < 3.9e-6, 'shares')
# 6, 7
D = {k: {n: [r[i][1] for r in DI[k]] for i, n in enumerate(DI['lengths'])} for k in ('one list', 'one list, reversed', 'look back')}; pc = lambda v: f'{100 * v:.0f}%' if v >= .00999 or v < .0005 else f'{100 * v:.1f}%'
so(all(len(DI[k]) == 10 for k in D) and not DI.get('preview'), 'ten runs of each digit network, not the preview')
C = {k: {n: [r[i] for r in CO[k]] for i, n in enumerate(CO['lengths'])} for k in ('one list', 'one list of 64', 'look back')}; so(all(len(CO[k]) == 10 for k in C) and CO['steps'] == 24000, 'ten long runs each'); full3 = lambda v: '{} ({} to {})'.format(*[pc(x) for x in (np.mean(v), min(v), max(v))])
A_ = {k: {n: [r[i] for r in FA[k]] for i, n in enumerate(FA['lengths'])} for k in C}; so(all(len(FA[k]) == 10 for k in C) and FA['steps'] == 24000, 'ten falling runs each')
for n in (8, 12, 16, 20): row(str(n), full3(D['one list'][n]), full3(C['one list'][n]), full3(A_['one list'][n]))
for name, k in (('one list of 32 numbers', 'one list'), ('with a look back', 'look back')): row(name, *[pc(np.mean(A_[k][n])) for n in (6, 12, 16, 20, 26)])
for n in (6, 8, 10, 12, 14, 16, 20, 22, 24, 26): row(str(n), *[full3(A_[k][n]) for k in C])
for n in (6, 8, 10, 12, 20, 22, 24, 26): row(str(n), *[full3(D[k][n]) for k in D])
for n in (6, 8, 10, 12, 14, 16, 20, 22, 24, 26): row(str(n), *[full3(C[k][n]) for k in C])
w = np.exp([5., 3] + [0] * 9); so(near(w[0], 148.4, .05) and near(w[1], 20.1, .05) and near(w.sum(), 177.5, .05) and near(w[0] / w.sum(), .84, .005) and near(w[1] / w.sum(), .11, .005), 'one step of the writer')
def ask(ws, p):
    X = np.array([dict(urgent=(1., 0), **{'not': (0, 1)}, question=(-1, 0))[w] + (0,) for w in ws]); X[0] += p; S = X @ X.T; a = np.exp(S); a /= a.sum(1, keepdims=True); return S, a, a @ X
U3, Q3 = ('urgent', 'not', 'question'), ('question', 'not', 'urgent'); S0, a0, n0 = ask(U3, (0, 0, 0)); S1, a1, n1 = ask(U3, (0, 0, 1)); S2, a2, n2 = ask(Q3, (0, 0, 1)); cl = lambda x, y: np.allclose(x, y, atol=6e-4)
so(cl(S0, ((1, 0, -1), (0, 1, 0), (-1, 0, 1))) and cl(a0, ((.665, .245, .090), (.212, .576, .212), (.090, .245, .665))) and cl(n0[:, :2], ((.575, .245), (0, .576), (-.575, .245))) and cl(n0.mean(0), ask(Q3, (0, 0, 0))[2].mean(0)) and abs(n0.mean(0)[0]) < 1e-9, 'every word asks, no places')
so(cl(S1, ((2, 0, -1), (0, 1, 0), (-1, 0, 1))) and cl(S1, S2) and cl(a1, a2) and cl(a1, ((.844, .114, .042), (.212, .576, .212), (.090, .245, .665))) and cl(n1[:, 0], (.802, 0, -.575)) and cl(n2[:, 0], (-.802, 0, .575)) and near(n1.mean(0)[0], .076) and near(n2.mean(0)[0], -.076) and abs(ask(('not', 'urgent', 'question'), (0, 0, 1))[2].mean(0)[0]) < 1e-9, 'the puzzle solved by hand')
e_ = np.exp([0., 4, 1, 0]); so(near(e_.sum(), 59.3, .05) and cl(e_ / e_.sum(), (.017, .920, .046, .017)), 'the look back at 4711')
RO = J('roads'); g_ = {k: [gm([r[i] for r in RO[k]]) for i in (0, 1)] for k in list(RO)[2:]}; so(all(g[1] > 2 * g[0] for g in g_.values()) and near(g_['LSTM, PyTorch'][1], 1e-8, 2e-9) and len(RO['LSTM, PyTorch']) == 10, f'two roads {g_}')
so(near(1 / 96 ** .5, .102) and near(32 ** .5 / 96 ** .5, .58, .005) and near(.5 ** 40 * 1e13, 9.1, .06) and near(1 / 41, .024), 'small numbers of sections 4, 5, 7'); from words import make_messages as mm_; so(max(len(m['text'].split()) for m in mm_(4000, seed=0)) == 24, 'longest message')
PA = J('patient_80')['runs']['plain']['0.0003']; late = [r[2] for r in PA if r[1] >= .99]; so(late == [161], f'patient runs {late}'); has('one of ten learned at 80, after 161 passes', 'at 40 fillers after 2 passes, where the plain network needed 28'); so(.88 < np.mean(A_['one list'][12]) < .93, 'nine of ten twelve-digit numbers')
st = np.array([[1., 0], [-1, 1], [0, 1]]); z = st @ np.array([2., 1]); e = np.exp(z); p = e / e.sum(); so(all(near(x, y) for x, y in zip([*e, e.sum(), *p, *(p @ st)], (7.389, .368, 2.718, 10.475, .705, .035, .259, .670, .295))), 'attention by hand')
L_ = 'plain with a look back'; so(all(learned(M[L_][n]) == 10 for n in M[L_] if n.isdigit()) and [learned(FAR[L_][n]) for n in ('200', '400')] == [10, 10] and near(gm([r[1] for r in M[L_]['40']]), .035), 'look back on the memory test')
hi = [[a > .9, b > .9] for a, b, _ in WE['runs']]; so([sum(map(lambda q: sum(q) == n, hi)) for n in (2, 1, 0)] == [2, 6, 2] and all(r[2] == 1 for r in WE['runs']), 'three ways to look'); so(all(max(q[u]) < .07 for q, w in zip(WE['average weight by place, urgent then calm'], hi) for u in (0, 1) if not w[u]), 'spread evenly otherwise')
# 8
for name, k in (("the word's list only", 'without places'), ("the word's list + a learned list for its place", 'with places')): v = [r[0] for r in OR[k]]; row(name, f(np.mean(v), 3), ran(v))
so(max(r[4] for r in OR['without places']) < 2e-7, 'twins get one score')
# A11
for k, name in (('plain', 'plain'), ('LSTM, PyTorch', "LSTM, PyTorch's start"), ('LSTM, keep 0.73', 'LSTM, forget bias 1'), ('LSTM, keep 0.98', 'LSTM, forget bias 4'), (L_, L_)):
    r = next(r for t in tables for r in t if r[0] == name and len(r) == 6); done['rows'] += 1
    for c, n in zip(r[1:], ('5', '10', '20', '40', '80')):
        v = gm([q[1] for q in M[k][n]]); w = float(c.replace(' × 10^', 'e')); so(near(v / w, 1, .05), f'{name} {n}: {v} against {c}')
q = HO['slope, first over last, 40 fillers, after training']; so(1e-56 < min(q) < 1.5e-55 and 1e-34 < max(q) < 1e-33, f'trained slope {min(q)} {max(q)}')
# the code
B = re.split(r'^# --- (\d+)\n', open(os.path.join(H, 'build_it.py')).read(), flags=re.M)[1:]; ns = {}
for n, c in zip(B[::2], B[1::2]):
    o = io.StringIO()
    with contextlib.redirect_stdout(o): exec(c, ns)
    k = 'b' + n; so(BL[k] == dict(code=c, out=o.getvalue()), f'block {n} is the code that runs, with its real output')
    for w, t in (('code', c), ('out', o.getvalue())): g = re.search(rf'<pre [^>]*data-{w}="{k}">(.*?)</pre>', full, flags=re.S).group(1); so(html.unescape(re.sub(r'<[^>]+>', '', g)).strip() == t.strip(), f'printed {w} {n}')
print(done, 'problems', bad); sys.exit(bool(bad))
