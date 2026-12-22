"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b + c × d = e" chain written in digits in the Reading tab is worked out again, at its printed precision;
2. numbers of the world's numbers.json and of out/numbers.json are formatted and must be in the Reading tab;
3. facts that the text states in words are asserted; the printed code is rerun and its output must be the real one."""
import contextlib, html, io, json, math, os, re, sys
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
full = open(os.path.join(H, '../index.html')).read(); cut = full[full.index('id="t-read"'):full.index('id="rd-s6"')]
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', cut, flags=re.S)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'[ \u00a0]+', ' ', plain).replace('−', '-'); page = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', page)
load = lambda f: json.load(open(os.path.join(H, f)))
W = load('../../src/world/numbers.json'); world = {k: v['value'] for k, v in W['by_hand'].items()}; cal = W['grown']['grown.calibration']['value']; byT = W['grown']['grown.loss_by_temperature']['value']; N = load('out/numbers.json'); B = load('out/blocks.json')
bad = 0; done = dict(chains=0, numbers=0, facts=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?(?:/\d+)?\)?'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/-])({num}(?: [×÷+-] {num})+) = (-?\d+(?:\.\d+)?(?:/\d+)?)(?!\d|\.\d| [×÷])', line):
        head = line[:m.start()].rstrip()
        if head[-1:] in '×÷+-/=' and head[-1:] not in ('=', ''): continue
        v = eval(re.sub(r'(\d+)/(\d+)', r'(\1/\2)', m.group(1)).replace('×', '*').replace('÷', '/')); w = eval(m.group(2)); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - w) > (1e-9 if '/' in m.group(2) else .5 * 10 ** -d + 1e-9 + (.0015 if d else 0)): fail('ARITHMETIC', m.group(0), 'is', v)


def on(v, d=0):
    done['numbers'] += 1; s = f'{v:.{d}f}'
    if not re.search(r'(?<![\d.])' + re.escape(s) + r'(?![\d]|\.\d)', page): fail('NOT ON PAGE', s)


def fact(c, s):
    done['facts'] += 1
    if not c: fail('FACT', s)


F, G, S, P = N['four'], N['grown'], N['watch'], N['prior']; ln = math.log
on(F['model']['products'][3], 5); on(F['honest']['products'][3], 4); on(F['even']['products'][3], 4); on(F['model']['products'][1], 3); on(F['model']['products'][2], 4); on(F['model']['total'], 3); on(F['model']['average'], 3); on(F['honest']['average'], 3); on(F['honest']['total'], 3)
fact(11.5 < F['honest']['products'][3] / F['model']['products'][3] < 12.5, 'about 12 times'); fact(abs(F['model']['average'] - world['truth.cross_entropy']) < 1e-9 and abs(F['honest']['average'] - world['truth.entropy']) < 1e-9, 'the world agrees')
for s in ('0.2', '0.5', '0.8'): on(N['knob'][s]['loss'], 3); on(N['knob'][s]['likelihood'], 4)
fact(22000 < math.exp(10) < 22050, 'e to the 10'); fact(round(math.exp(-4 * 1.040), 4) == .0156, 'back from the loss')
D = N['descent']
for k in (0, 1, 2, 5, 10):
    for v in D[k]['q']: on(v, 3)
    if k != 2: on(D[k]['loss'], 3)
fact(all(abs(a - b) < 1e-3 for a, b in zip(D[0]['slope'], (.415, -.005, -.410))), 'slopes of the setup'); fact(D[2]['q'][1] > D[1]['q'][1] > D[0]['q'][1], 'dog rises')
for k in ('own_loss', 'honest_on_ten', 'habit_loss'): on(N['ten'][k], 3)
fact(N['brier']['honest'] < N['brier']['sat'] and N['brier']['honest'] < N['brier']['model'], 'squared differences reward honesty'); fact(min(N['moved'].values()) > F['honest']['average'], 'small lies cost')
rng = np.random.default_rng(0); hp = np.array([.25, .25, .5]); R = rng.dirichlet([1, 1, 1], 20000); fact((-(np.log(R) @ hp)).min() >= F['honest']['average'] and (1 - 2 * R @ hp + (R ** 2).sum(1)).min() >= .625 - 1e-9 and (1 - R @ hp).min() >= .5, 'no model of 20,000 beats the honest one on minus ln or on squared differences; 0.5 is the floor of the simple loss')
b = [v for v in cal if abs(v['from'] - .6) < 1e-9][0]; fact(round(b['confidence'], 2) == .65 and round(b['accuracy'], 2) == .64, 'claims of 0.65')
for k in ('1.000', '2.000', '2.071'): on(S[k]['nll'], 3)
on(S['2.071']['squares'], 3); on(N['watch_constant'], 3); on(S['1.000']['densities'][0], 3); on(S['1.000']['densities'][2], 6); on(.5 * ln(2 * math.pi), 3); on(1 / math.sqrt(2 * math.pi), 3); on(.5 * ln(2 * math.pi) + .5, 3)
grid = np.linspace(-3, 6, 9001); x, y = np.array([1., 2, 3]), np.array([2., 3, 7]); sq = ((np.outer(grid, x) - y) ** 2).sum(1); fact(abs(grid[sq.argmin()] - 29 / 14) < 1e-3, 'best w by trying'); fact(abs(grid[(sq / 2 + grid ** 2 / 2).argmin()] - 29 / 15) < 1e-3, 'with the prior by trying'); fact(abs(grid[(sq / 2 + 2 * grid ** 2).argmin()] - 29 / 18) < 1e-3, 'tau 0.5 by trying'); fact(abs(grid[(5 * sq + grid ** 2 / 2).argmin()] - 290 / 141) < 1e-3, 'ten times the data by trying')
for k in ('none', 'one', 'half_sd', 'ten_times'): on(P[k], 3)
av = lambda c, r: grid9[((sq9 * r / 2) / (3 * r) + c * grid9 ** 2 / 2).argmin()]; grid9 = np.linspace(1.8, 2.2, 40001); sq9 = ((np.outer(grid9, x) - y) ** 2).sum(1)
fact(abs(av(1 / 3, 1) - 29 / 15) < 2e-5 and abs(av(1 / 3, 10) - 29 / 15) < 2e-5 and abs(av(1 / 30, 10) - 290 / 141) < 2e-5 and abs(1 / (30 * .1) - 1 / 3) < 1e-9, 'decay constant on an average loss')
wt = torch.tensor(0., dtype=torch.double, requires_grad=True); op = torch.optim.SGD([wt], lr=.1, weight_decay=1 / 3)
for _ in range(400): op.zero_grad(); (((wt * torch.tensor(x) - torch.tensor(y)) ** 2).mean() / 2).backward(); op.step()
fact(abs(wt.item() - 29 / 15) < 1e-6, 'weight_decay of plain SGD is the constant')
for wd, want in ((2 / 3, 29 / 15), (1 / 3, 2.)):
    wt = torch.tensor(0., dtype=torch.double, requires_grad=True); op = torch.optim.SGD([wt], lr=.05, weight_decay=wd)
    for _ in range(600): op.zero_grad(); torch.nn.functional.mse_loss(wt * torch.tensor(x), torch.tensor(y)).backward(); op.step()
    fact(abs(wt.item() - want) < 1e-6, 'mse_loss doubles the constant')
zt = torch.tensor(20.); fact(torch.sigmoid(zt).item() == 1 and torch.isinf(-torch.log(1 - torch.sigmoid(zt))) and torch.nn.functional.binary_cross_entropy_with_logits(zt, torch.tensor(0.)).item() == 20, 'rounding of the sigmoid at 20')
fact(torch.__version__.startswith('2.15.0') and np.__version__ == '2.5.5', 'the versions named in Build it')
fact(round(.25 * ln(.25 / .24) - .5 * ln(.51 / .5), 4) == .0003, 'the whole move of 0.01'); fact(round(D[1]['q'][1] - .25, 3) == .05, 'slope of dog, second update')
fact(round(float(np.array(D[0]['q']) @ [2, 1, 0]), 3) == 1.575, 'expected score'); zz = np.linspace(-6, 6, 50); fact(np.allclose(np.log(np.exp(zz) + 1) - zz, -np.log(1 / (1 + np.exp(-zz)))) and np.allclose(np.log(np.exp(zz) + 1), -np.log(1 - 1 / (1 + np.exp(-zz)))) and np.allclose((zz - 3) ** 2 / 2, zz ** 2 / 2 - 3 * zz + 4.5), 'the three losses written in z')
m = np.linspace(0, 10, 10001); t = np.array([1., 2, 9]); fact(abs(m[((m[:, None] - t) ** 2).sum(1).argmin()] - 4) < 1e-3 and abs(m[abs(m[:, None] - t).sum(1).argmin()] - 2) < 1e-3, 'mean and median')
g = N['sigmoid']; on(g['q'], 4); on(-g['ln_slope'], 3); on(-g['sq_slope'], 3); fact(74.5 < g['ln_slope'] / g['sq_slope'] < 75.5, '75 times'); fact(round(g['q'] * (1 - g['q']), 5) == .00665, 'slope of the sigmoid')
for v in N['spam']: on(v, 3)
O, X, I = G['over'], G['fixed'], G['original']; on(O['words']); on(O['claimed'], 3); on(O['right'], 3); on(O['loss'], 3); on(X['claimed'], 3); on(X['loss'], 3); on(O['gap'], 3); on(X['gap'], 3); on(I['gap'], 3); on(N['fit']['T'], 3); on(1 / .7, 3); on(O['groups'][8][1], 3); on(O['groups'][8][2], 3); fact(all(v[1] > v[2] for v in O['groups']), 'every group lies below'); fact(max(abs(v[1] - v[2]) for v in X['groups']) < .013, 'within 0.013'); fact(O['right'] == X['right'] == I['right'], 'accuracy does not move'); fact(N['fit']['stories'] == [1100, 1099], 'stories')
WT = dict(zip(byT['T'], byT['loss']))[.7] if isinstance(byT, dict) else None
pool = [(O['words'] * O['loss'] + N['fit_words'] * dict(map(tuple, N['curve']))[1]) / (O['words'] + N['fit_words']), WT]; fact(abs(pool[0] - pool[1]) < 1e-3, f'both halves together give the world number {pool}')
q3 = lambda T: np.exp(np.array([2, 1, 0]) / T) / np.exp(np.array([2, 1, 0]) / T).sum(); L3 = [-(hp @ np.log(q3(T))) for T in np.geomspace(.3, 1e4, 400)]; fact(all(a > b for a, b in zip(L3, L3[1:])) and round(L3[-1], 3) == 1.099, 'no temperature repairs the wrong order'); on(ln(3), 3)
text = html.unescape(re.sub(r'<[^>]+>', '', raw)); space = {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    if out.getvalue() != B[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (c.strip(), out.getvalue().strip()):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
from grown import batches, fit_half
k1, seen = 1., []
for r in range(25):                                         # the loop of block 3 with its slope in two parts
    ex = got = 0.
    for zz, cc in batches(fit_half):
        zz = zz / .7; qq = np.exp(k1 * (zz - zz.max(axis=1, keepdims=True))); qq /= qq.sum(axis=1, keepdims=True)
        ex += float((qq * zz).sum()); got += float(zz[np.arange(len(cc)), cc].sum())
    ex /= len(fit_half); got /= len(fit_half); k1 -= .05 * (ex - got); seen.append(1 / k1)
    if r == 0: on(ex, 2); on(got, 2); on(ex - got, 2)
on(seen[0], 3); on(seen[9], 3); fact(all(round(v, 3) == 1.446 for v in seen[15:]) and round(seen[14], 3) != 1.446, 'T from round 16 on')
print(done, 'problems', bad); sys.exit(1 if bad else 0)
