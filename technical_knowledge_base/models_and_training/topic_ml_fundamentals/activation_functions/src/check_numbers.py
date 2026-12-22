"""The lesson's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/mlf/venv/bin/python -B src/check_numbers.py
1. every "a × b + c = e" chain written in digits on the Reading tab is worked out again, at its printed precision;
2. every table and number of the lesson is compared with the world's numbers.json, out/numbers.json, the released configs and the recorded digits runs;
3. facts that the text states in words are asserted, and the printed code and output must be the real ones (rerun here).
The older tabs have their own checks: recompute.py, check_core.mjs, slope_numbers.mjs."""
import contextlib, html, io, json, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
built = open(os.path.join(H, '../index.html')).read(); built = built[built.index('id="t-read"'):built.index('id="t-adv"')]
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', built, flags=re.S)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', re.sub(r'[ \u00a0]+', ' ', plain).replace('−', '-'))
load = lambda f: json.load(open(os.path.join(H, f))); world = load('../../src/world/numbers.json'); W = {k: v['value'] for k, v in world['by_hand'].items()}; S = world['measured']['small']; N = load('out/numbers.json'); B = load('out/blocks.json'); C = load('inputs/configs_2026-12.json')['models']; T = load('inputs/dead_relu_toy.json')['runs']
bad = 0; done = dict(chains=0, rows=0, facts=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?\)?'; expr = rf'\(?{num}(?: [×÷+-] {num})+\)?(?: [×÷+-] {num})*'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/-])({expr}) = (-?\d+(?:\.\d+)?)(?!\d|\.\d| [×÷]|/|%)', line):
        if line[:m.start()].rstrip()[-1:] in ('×', '÷', '+', '-', '/') or m.group(1).count('(') != m.group(1).count(')'): continue
        v = eval(m.group(1).replace('×', '*').replace('÷', '/')); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - float(m.group(2))) > .5 * 10 ** -d + 1e-9 + (.0006 if d else 0): fail('ARITHMETIC', m.group(0), 'is', v)
tables = [[[re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', c))).strip().replace('−', '-').replace(',', '') if re.fullmatch(r'[\s−\d.,%]+', html.unescape(re.sub(r'<[^>]+>', '', c))) else re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', c))).strip().replace('−', '-') for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', t, flags=re.S)] for t in re.findall(r'<table.*?</table>', raw, flags=re.S)]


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


f = lambda v, d: f'{v:.{d}f}'; pc = lambda v: f'{100 * v:.1f}%'; relu = lambda v: np.maximum(0, v); near = lambda a, b, t=1e-9: np.allclose(a, b, atol=t, rtol=0)
cases = ['new, short wait', 'new, long wait', 'regular, short wait', 'regular, long wait']; r = np.array([0, 0, 1, 1]); l = np.array([0, 1, 0, 1])
# 1
h1, h2 = relu(l - r), relu(r - l); z = 2 * h1 + 2 * h2 - 1; so(z.tolist() == [-1, 1, 1, -1], 'corner scores')
for i, c in enumerate(cases): row(c, (l - r)[i], h1[i], (r - l)[i], h2[i], z[i], 'yes' if z[i] > 0 else 'no')
so((2 * relu(r + l) - 4 * relu(r + l - 1) - 1).tolist() == [-1, 1, 1, -1], 'the other two units')
# 2
u = lambda x: 4 - max(0, x) + max(0, x - 5) + max(0, x - 12)
for x in (2, 8, 14): so(any(q[0] == str(x) and q[1:4] == [str(max(0, x - a)) for a in (0, 5, 12)] and q[4].endswith(f'= {u(x)}') for t in tables for q in t if len(q) == 5), f'three units at {x}'); so(4 - x + x - 5 + x - 12 == x - 13, 'without the bend')
row('largest gap to the curve (in probability)', *[f(N['copies'][k]['largest gap'], 3) for k in '12348']); so(N['copies']['8']['largest gap'] <= .0045, 'eight units')
for a, b in ((.6, 0), (.4, 0), (0, .4), (0, .6)): z = 2 * max(0, a - b) + 2 * max(0, b - a) - 1; row(f'{a:g}', f'{b:g}', f'{max(0, a - b):g}', f'{max(0, b - a):g}', f'{z:.1f}', 'yes' if z > 0 else 'no')
# 3 and 5: the inbox
I = N['inbox']; wb = S['width_and_bends_accuracy_loss']; 
row('no clues: always the share of urgent messages', 1, pc(I['always the share']['mean'][0]), f(I['always the share']['mean'][1], 3)); row("line with three made-up clues", 10, pc(I['line, made-up clues']['mean'][0]), f(I['line, made-up clues']['mean'][1], 3)); row('the rule itself', '', pc(I['best possible']['mean'][0]), f(I['best possible']['mean'][1], 3)); has(f"{pc(I['two layers, ReLU, told who is new']['mean'][0])} and a loss of {f(I['two layers, ReLU, told who is new']['mean'][1], 3)}"); row('line', 7, pc(I['line']['mean'][0]), f(I['line']['mean'][1], 3)); row('two hidden layers, no bend', '1313', pc(I['two layers, no bend']['mean'][0]), f(I['two layers, no bend']['mean'][1], 3)); row('two hidden layers, ReLU', '1313', pc(I['two layers, ReLU']['mean'][0]), f(I['two layers, ReLU']['mean'][1], 3))
so(N['weights'] == {'line': 7, 'two layers of 32': 1313} and max(N['no_bend_is_a_line']) < 1e-5, 'weights; no bend is a line')
loss = lambda k: f(wb[k]['mean'][1], 3)
for k in (1, 8, 32): v = wb[f'{k} units']['mean']; row(f'one layer, {k} unit' + 's' * (k > 1), f'{100 * v[0] + 1e-9:.1f}%', f(v[1], 3))
row('two layers of 32', pc(wb['two layers of 32, ReLU']['mean'][0]), loss('two layers of 32, ReLU')); row('eight layers of 32', pc(I['8 layers, ReLU']['mean'][0]), f(I['8 layers, ReLU']['mean'][1], 3))
so(max(wb['32 units']['mean'][1], I['8 layers, ReLU']['mean'][1]) - wb['two layers of 32, ReLU']['mean'][1] < wb['32 units']['sd'][1] and I['8 layers, ReLU']['mean'][0] - wb['32 units']['mean'][0] < wb['32 units']['sd'][0], 'the last three rows differ by less than the inboxes do')
assert near([I['two layers, ReLU']['mean'][1], I['two layers, no bend']['mean'][1]], [wb['two layers of 32, ReLU']['mean'][1], wb['two layers of 32, no bend']['mean'][1]], 1e-3)
t = N['tent']; row('units in all', 2, 4, 6, 20); row('straight pieces', 2, 4, 8, 1024); row('units a single layer would need, for the same shape', 2, 4, 8, 1024); q = [0, .125, .25, .375, .5, .75, 1]; tn = lambda v: 2 * max(0, v) - 4 * max(0, v - .5); row('t, after layer 1', *[f'{tn(v):g}' for v in q]); row('out, after layer 2', *[f'{tn(tn(v)):g}' for v in q]); row('folds', 0, 1, 2, 3, 7); so([t[f'pieces after {k}'] for k in (1, 2, 3, 10)] == [2, 4, 8, 1024] and t['1'][2] == .5 and t['1'][6] == .5, 'tents')
# 4
for i, c in enumerate(cases): v = np.array(N['first_draws']['1'][0][0]) @ [r[i], l[i]]; row(c, f'{v:.2f}' if v else '0', '0')
row('starts that solve it', *[f"{100 * N['starts'][k]['solved']:.0f}%" for k in '2348']); so(all(0 <= N['starts'][k]['solved after 10,000 steps'] - N['starts'][k]['solved'] < .005 for k in '2348'), 'after 10,000 steps')
q = N['starts']['2']['by units on at the start [starts, solved]']; so(q['0'][0] + q['1'][0] == 1763 and q['0'][1] + q['1'][1] == 0 and q['2'][0] == 2237 and round(100 * (1 - q['2'][1] / q['2'][0])) == 73 and .48 < 1763 / N['starts']['2']['failed'] < .53, 'dead and living starts'); so(round(100 * 1763 / 4000) == 44, '44%'); has('In 44% of the starts', '-ln(0.5) = 0.693', '73% failed'); Q = N['stuck starts of build_it']; so(near(Q['1']['probabilities'], [1 / 3, 1, 1 / 3, 1 / 3], 1e-3) and near(Q['0']['probabilities'], [.5, 1, .5, 0], 1e-3) and near([Q['0']['units'][0], Q['0']['units'][2]], 0) and min(max(u[j] for u in Q['0']['units']) for j in (0, 1)) > 0 and near([Q['1']['units'][i] for i in (0, 2, 3)], 0), 'the two stuck starts'); so(abs((np.log(3) + 2 * np.log(1.5)) / 4 - .477) < .0005 and abs(np.log(2) / 2 - .347) < .0005, 'the plateaus')
# 6
for i, (a, o, s, p) in enumerate(N['chain'], 1): row(str(i), f'{a:.3f}' if i > 1 else '2', f(o, 3), f(s, 3), f'{p:.{[3, 4, 4, 4][i - 1]}f}')
so(abs(N['chain_nudge'] - N['chain'][-1][3]) < 1e-7 and f(N['sigmoid at 2'][0], 6) == '0.880797' and f(N['sigmoid at 2'][1], 6) == '0.880902', 'the chain by nudging'); has('0.880797', '0.880902'); so([f(N['tanh'][k][1], 2) for k in '123'] == ['0.42', '0.07', '0.01'], 'tanh slopes')
DS = load('out/deep_starts.json')['trained']; dl = lambda k, n: DS[f'{k}, {n} layers']['held-out loss']; so(all(v['runs'] == 32 for v in DS.values()) and len(DS) == 6, '32 runs')
for k in ('sigmoid', 'tanh', 'ReLU'): row(k, f(dl(k, 'two'), 3), f(dl(k, 'eight'), 3))
so(abs(dl('tanh', 'two') - dl('ReLU', 'two')) < .002 and dl('ReLU', 'eight') - dl('ReLU', 'two') < .01 and min(dl(k, 'eight') - dl(k, 'two') for k in ('sigmoid', 'tanh')) > .04, 'ReLU nearly keeps its result, the S-shapes lose'); so(f(np.tanh(1), 3) == '0.762' and round(100 * .75 ** 2) == 56, 'tanh at 1; both units escape'); has('3/4 × 3/4 = 56%', '1.462 - 0.269 = 1.193')
# 7
o = N['one_step']; so(o['slopes'] == [2.5, 1.5] and near(o['0.1']['sums'], [.6, 1.1]) and near(o['1.0']['sums'], [-3, -7]) and near(o['0.1']['w, b'], [.25, .35]), 'one step')
X = lambda a, lr: [x for x in T if x['act'] == a and x['lr'] == lr]; so([sum(x['dead_layers']) for x in T if x['act'] == 'relu' and x['lr'] <= .04].count(0) == 19 and sum(sum(x['dead_layers']) for x in T if x['act'] == 'relu' and x['lr'] <= .04) == 1 and all(not x['nan'] and max(x['dead_layers']) == 128 and x['acc'] < .12 for x in X('relu', .08)) and all(x['nan'] for x in X('leaky', .08)) and len(X('relu', .08)) == 5, 'digits')
sm = N['smooth']
for j, (k, d) in enumerate((('ReLU', 0), ('SiLU', 3), ('GELU', 3))): row(k, *[f(sm[x][j], d) if sm[x][j] else '0' for x in ('-3', '-1', '0', '1', '3')])
has(f"{loss('two layers of 32, ReLU')} with ReLU, {loss('two layers of 32, GELU')} with GELU and {f(I['two layers, SiLU']['mean'][1], 3)} with SiLU")
# 8
g = N['gated_unit']
for i, c in enumerate(cases): row(c, f"{g['gate sum'][i]:.0f}", f(g['silu'][i], 3), f"{g['value'][i]:.0f}", f(g['product'][i], 3), 'yes' if g['product'][i] > 0 else 'no')
for c in [c for c in C if any(q and q[0] == c['name'] for t in tables for q in t)]: row(c['name'], c['d'], c['h'], f"{c['h'] / c['d'] + 1e-9:.2f}", 'GELU' if 'gelu' in c['act'] else 'SiLU')
adv = open(os.path.join(H, 'parts/30_tab_adv_c.html')).read(); so(all(f"<td>{c['name']}</td><td>{'GELU' if 'gelu' in c['act'] else 'SiLU'}</td><td class=\"n\">{c['d']:,}</td><td class=\"n\">{c['h']:,}</td><td class=\"n\">{c['h'] / c['d'] + 1e-9:.2f}</td>" in adv for c in C) and len(C) == 7, 'seven models in Advanced'); w = np.array([1, 2]); hid = relu(np.array([[1, 0], [1, -1], [0, 1]]) @ w); so(hid.tolist() == [1, 0, 2] and (np.array([[1, 0, -1], [0, 1, 1]]) @ hid).tolist() == [-1, 2], 'tiny plain block'); gs = np.array([[1, 0], [1, -1]]) @ w; pr = gs / (1 + np.exp(-gs)) * (np.array([[0, 1], [1, 0]]) @ w); so([f(q, 3) for q in np.array([[1, 0], [1, 1]]) @ pr] == ['1.462', '1.193'] and [f(q, 3) for q in pr] == ['1.462', '-0.269'], 'tiny gated block'); so(f(np.exp(.05), 2) == '1.05' and round(.4 * np.exp(.05), 2) == .42, 'what 0.05 means'); G = lambda v: v * .5 * (1 + __import__('math').erf(v / 2 ** .5)); so(f(G(-1), 3) == '-0.159', 'GELU at -1')
# the printed code
text = html.unescape(re.sub(r'<[^>]+>', '', raw)); space = {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    if out.getvalue() != B[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (c.strip(), out.getvalue().strip()):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
print(done, 'problems', bad); sys.exit(1 if bad else 0)
