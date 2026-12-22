"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b + c × d = e" chain written in digits in the Reading tab is worked out again, at its printed precision;
2. numbers of the world's numbers.json and of out/numbers.json are formatted and must be in the Reading tab (or the Advanced tab);
3. facts that the text states in words are asserted; the printed code is rerun and its output must be the real one."""
import contextlib, html, io, json, math, os, re, sys
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../../src/world')); sys.path.insert(0, H); sys.dont_write_bytecode = True
full = open(os.path.join(H, '../index.html')).read()
def flat(cut):
    raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', cut, flags=re.S)
    s = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
    return raw, re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', re.sub(r'[ \u00a0]+', ' ', s).replace('−', '-'))
raw, page = flat(full[full.index('id="t-read"'):full.index('id="t-adv"')]); _, adv = flat(full[full.index('id="t-adv"'):full.index('id="t-more"')])
load = lambda f: json.load(open(os.path.join(H, f)))
world = {k: v['value'] for k, v in load('../../src/world/numbers.json')['by_hand'].items()}; N = load('out/numbers.json'); B = load('out/blocks.json')
bad = 0; done = dict(chains=0, numbers=0, facts=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?(?:/\d+)?²?\)?'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/-])({num}(?: [×÷+-] {num})+) = (-?\d+(?:\.\d+)?(?:/\d+)?)(?!\d|\.\d| [×÷+-])', line):
        if line[:m.start()].rstrip()[-1:] in tuple('×÷+-/√'): continue
        v = eval(re.sub(r'(\d+)/(\d+)', r'(\1/\2)', m.group(1)).replace('²', '**2').replace('×', '*').replace('÷', '/')); w = eval(m.group(2)); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - w) > (1e-9 if '/' in m.group(2) else .5 * 10 ** -d + 1e-9): fail('ARITHMETIC', m.group(0), 'is', v)


def on(v, d=0, where=None):
    done['numbers'] += 1; s = f'{v:.{d}f}'
    if not re.search(r'(?<![\d.])' + re.escape(s) + r'(?![\d]|\.\d)', page if where is None else where): fail('NOT ON PAGE', s)


def fact(c, s):
    done['facts'] += 1
    if not c: fail('FACT', s)


q = np.array(world['model.q'] if 'model.q' in world else [math.exp(v) / (math.e ** 2 + math.e + 1) for v in (2, 1, 0)]); near = lambda a, b, t=1e-9: abs(a - b) < t
r7 = __import__('model')
g7 = r7.rng(7); fact(all(near(a, g7()) for a in world['sampling.uniforms']) and world['sampling.words'] == N['first12'] and all(near(a, b) for a, b in zip(world['sampling.gumbel_scores'], N['gumbel_first']['sum'][0])), 'the world agrees on the draws')
fact(all(near(a, b) for a, b in zip(world['sampling.importance_weights'], N['is']['weights'])) and all(near(a, b) for a, b in zip(world['sampling.score_function_variance'], (N['sf']['plain']['total'], N['sf']['base']['total']))), 'the world agrees on the weights and the variances')
[on(v, d, adv) for v, d in ((N['entropy'][0], 3), (N['entropy'][1], 3), (N['entropy'][1] / 10, 3), (N['entropy'][1] / 100, 4))]
V = N['vi']; [on(v, d, adv) for v, d in ((V['1']['score'], 1), (V['1']['base'], 1), (V['100']['score'], 0), (V['100']['base'], 0))]; fact(abs(V['sim10'][0] / V['10']['score'] - 1) < .03 and abs(V['sim10'][1] / V['10']['base'] - 1) < .03 and abs(V['sim10'][2] - 3.5) < .4 and round(V['elbo'], 4) == -3.1689, 'the ELBO variances against draws')
fact(64000 < V['100']['score'] / 6.25 < 65500 and V['100']['base'] / 6.25 == 200.04 or near(V['100']['base'] / 6.25, 200, .1), '65,000 and 200 times')
fact(near(q[2] * (1 - q[2]), N['mc']['sd'] ** 2), 'variance of the reward = slope'); fact(near(N['sf']['best'][0], q[1]), 'best baseline = dog, for these scores'); z5 = np.exp([2., .5, 0]); z5 /= z5.sum(); S5 = np.eye(3) - z5; fact(not near(z5[2] * (S5[2] ** 2).sum() / (z5 @ (S5 ** 2).sum(1)), z5[1], .01), 'and not for uneven scores')
fact(N['first12'].count(0) == 9 and N['first12'].count(1) == 2 and N['first12'].count(2) == 1, 'nine cats, two dogs, one sat'); fact([N['nudge'][k][0] for k in ('12', '1000', '100000')] == [0, 4, 146], 'words that changed')
for v in N['stack']['12'] + N['stack']['100000'] + N['gumbel']['100000']: on(v, 3)
for a, b in zip(N['gumbel_first']['noise'][:2], N['gumbel_first']['sum'][:2]):
    for v in a + b: on(v, 3)
fact(N['gumbel_first']['words'][:2] == [2, 0], 'sat, then cat')
on(N['normal_noise'][2], 3); on(N['mc']['sd'], 3); on(N['mc']['se']['10000'], 5); on(N['mc']['se']['100'], 4); on(round(N['mc']['for_tenth'], -1)); on(N['stack']['100'][2], 3); on(N['stack']['10000'][2], 4); on(N['stack']['100000'][2], 4)
fact(len(str(2000 ** 20)) == 67, '67 digits'); fact(99000 < .000999 / .0001 ** 2 < 101000, 'a rare sat needs 100,000')
I = N['is']; [on(v, 3) for v in I['weights']]; on(I['est']['12'], 3); on(I['sd'], 3); fact(near(I['ratio'], 10.1, .05), 'ten times'); fact(round(I['rare']['none_in_1000'], 2) == .37, 'no sat in 1,000'); on(1.1 ** 100); on(I['sum12'] / 12, 3)
s = N['sf']; g = q * (np.array([0, 0, 1]) - q[2]); fact(all(near(a, b) for a, b in zip(s['plain']['mean'], g)) and all(near(a, b) for a, b in zip(world['sampling.grad_prob_sat'], g)), 'the estimator is right on average, and the world agrees')
for v in g: on(abs(v), 3)
on(s['plain']['var'][2], 4); on(s['plain']['sd'][2], 3); on(s['ten']['sd'][2], 3); on(s['ten_base']['sd'][2], 3); on(s['plain']['total'], 4); on(s['base']['total'], 4); on(s['best'][1], 4); on(s['best'][0], 3); fact(176 < s['ten']['var'][2] / s['ten_base']['var'][2] < 178 and round(s['ten']['sd'][2] / s['ten_base']['sd'][2], 1) == 13.3, '177 times')
bs = np.linspace(0, 1, 2001); S = np.array(N['score']); tot = [sum((q @ ((np.array([0, 0, 1.]) - b)[:, None] * S) ** 2) - g ** 2) for b in bs]; fact(near(bs[int(np.argmin(tot))], s['best'][0], .001), 'best constant by trying')
sq = N['square']; fact(near(sq['score'][1], 30, .3) and near(sq['base'][1], 18, .2) and near(sq['path'][1], 4, .02) and all(near(v[0], 2, .01) for v in sq.values()), '30, 18, 4 by 4 million draws'); [on(v, 0, adv) for v in (41412, 612)]; fact(all(abs(N['dims_sim'][d][0] / N['dims'][d]['score'] - 1) < .03 and abs(N['dims_sim'][d][1] / N['dims'][d]['base'] - 1) < .03 for d in N['dims']), 'the formulas for d numbers')
E6 = [1, 0, 1, 0, 3, 0, 15]; ev = lambda c: sum(a * E6[k] for k, a in enumerate(c)); fact(ev(np.polymul([1, 2, 1, 0], [1, 2, 1, 0])[::-1]) == 34 and ev(np.polymul([1, 2, -1, 0], [1, 2, -1, 0])[::-1]) == 22, 'the aside\'s second moments')
st = N['step']; on(st['path'][1], 1); on(st['score'][1], 2); on(st['path'][0], 2); on(st['score'][0], 2); fact(st['zero_share'] > .8 and near(.09003 * 5.554 ** 2 - .25, 2.527, .0006), 'most draws of the step say nothing; variance of a weighted draw')
near_ = lambda a, b, d: round(a, d) == b; Pq = lambda r, b: q @ (((np.array(r) - b) * (np.array([0, 0, 1]) - q[2])) ** 2) - g[2] ** 2
fact(near_(Pq([10, 10, 11], 0), 9.751, 3) and near_(Pq([10, 10, 11], 10 + q[2]), .0551, 4), 'both variances of section 6')
for v, d in [(v, 4) for v in s['plain']['var'] + s['base']['var']]: on(v, d)
z1 = np.array([2, 1, 0.]); qa = np.exp(z1) / np.exp(z1).sum(); qb = np.exp(z1 + [0, 0, .01]); qb /= qb.sum(); c = abs(np.cumsum(qa) - np.cumsum(qb))[:2]; fact(near_(c[0], .0006, 4) and near_(c[1], .0008, 4) and near_(c.sum(), .0014, 4) and N['nudge']['100000'][0] == 146, 'the strips')
S1 = N['soft']['1']['slopes']; fact([round(a / b - 1, 2) for a, b in zip(S1, g)] == [-.05, .39, .07], 'bias of the three slopes'); on(abs(S1[1]), 4); on(abs(g[1]), 4)
lam = N['metro_table']['M'][0][0] - .5; fact(near((1 + lam) / (1 - lam), N['metro_table']['cost'][0]) and near_(lam, .248, 3) and near_(lam / (1 - lam), .330, 3), '1.66 from 0.748 and 0.5')
fact(near_(math.sqrt(.665 * .335 / 1e5), .0015, 4) and 99000 < .001 * .999 / 1e-8 < 103000, 'two standard errors'); fact([round(v, 3) for v in world['sampling.uniforms'][:4]] == [.012, .062, .977, .699], 'the numbers of the two worked steps')
fact(near(N['wiggle']['path_var'], 50, .01) and near(N['wiggle']['score_sim'], .5, .01), 'the wave')
for T in ('1', '0.5', '0.1'): o = N['soft'][T]; on(o['mean_share'], 3); on(o['slopes'][2], 4); on(o['sd'], 3); [on(v, 3) for v in o['draw2']]
fact(round(N['soft']['1']['slopes'][2] / g[2] - 1, 2) == .07, 'bias of 7%'); fact(N['soft']['0.1']['sd'] > s['plain']['sd'][2] > s['base']['sd'][2] > N['soft']['1']['sd'], 'who is noisier'); fact(all(v['se'] < 2e-4 for v in N['soft'].values()), 'the soft averages are known to 0.0002')
h = N['habit']; m = N['metro']; [on(v, 3) for v in h['100000'] + m['100000']]; fact([h['first'].count(k) for k in range(3)] == [6, 4, 2] and [m['first'].count(k) for k in range(3)] == [6, 6, 0], 'twelve steps of both walks'); fact([x[:2] + [x[4]] for x in m['steps'][:2]] == [[0, 1, True], [1, 2, False]], 'the two worked steps')
H3 = np.array([[.25, .25, .5], [.5, .25, .25], [.5, .25, .25]]); fact(np.allclose(np.array([.4, .25, .35]) @ H3, [.4, .25, .35]), 'long run of the habit'); t = N['metro_table']; fact(np.allclose(t['q_after_a_step'], q), 'q stays'); on(t['cost'][0], 2); on(t['flow_cat_dog'][0], 3); fact(near(*t['flow_cat_dog']) and near(*t['flow_cat_sat']), 'balance')
[on(v, 3, adv) for r in t['M'] for v in r]; [on(v, 2, adv) for v in t['cost'] + t['habit_cost']]; on(552, 0, adv); on(I['sum12'], 3, adv); w12 = np.array(I['weights'])[N['first12']]; on((w12 ** 2).sum(), 2, adv); on(w12.sum() ** 2 / (w12 ** 2).sum(), 1, adv); on(w12.max() / w12.sum(), 3, adv); fact(round(q[0] * q[2] / (1 - q[0]), 3) == .179, 'cat then sat without replacement')
G = np.random.default_rng(3).gumbel(size=(400000, 3)) + [2, 1, 0]; o = (-G).argsort(1); fact(near(((o[:, 0] == 0) & (o[:, 1] == 2)).mean(), .179, .003), 'Gumbel top-k'); fact(near(E6[6], 15), 'variance 15 at mean 0')
# printed torch facts
z = torch.tensor([2., 1., 0.], requires_grad=True); hard = torch.nn.functional.gumbel_softmax(z, hard=True); hard[2].backward(); fact(set(hard.detach().round(decimals=4).tolist()) <= {0., 1.} and z.grad.abs().sum() > 0, 'straight-through: hard forward, soft gradient')
M_ = np.array(N['metro_table']['M']); J = np.zeros((3, 3)); J[0] = q; d_ = np.eye(3)[0]; apart = []
for _ in range(6): J = J - np.diag(np.diag(J)); apart.append(J.sum()); fact(abs(d_ - q).sum() / 2 <= apart[-1] + 1e-12, 'shares within the chance of not having met'); J = M_.T @ J @ M_; d_ = d_ @ M_
fact([round(apart[1], 2), round(apart[2], 2), round(apart[5], 3)] == [.18, .1, .017], 'A5: two walks from cat')
fact(torch.__version__.startswith('2.15.0') and np.__version__ == '2.5.5', 'the versions named in Build it')
text = html.unescape(re.sub(r'<[^>]+>', '', raw)); space = {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    if out.getvalue() != B[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (c.strip(), out.getvalue().strip()):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
print(done, 'problems', bad); sys.exit(1 if bad else 0)
