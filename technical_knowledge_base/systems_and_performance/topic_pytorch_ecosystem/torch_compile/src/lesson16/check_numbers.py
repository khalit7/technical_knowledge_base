"""Numbers and claims of lesson 16's text against cpu.json, card.json and by hand. usage: python3 -B lesson16/check_numbers.py"""
import html, json, os, re, statistics as S
H = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(H + '/cpu.json')); K = json.load(open(H + '/card.json')) if os.path.exists(H + '/card.json') else {}; n = 0
raw = open(H + '/../../index.html').read(); raw = raw[raw.index('id="t-read"'):raw.index('id="t-adv"')]; page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', raw))); sq = page.replace(' ', '')
def ok(c, what):
    global n; n += 1; assert c, what
def says(*p):
    for q in p: ok(q.replace(' ', '') in sq, 'not on the page: ' + q)
# by hand
x = [1, 2, 3, 4]; a = [v * 3 for v in x]; b = [v + 1 for v in a]; ok((a, b, [v / 2 for v in b]) == ([3, 6, 9, 12], [4, 7, 10, 13], [2, 3.5, 5, 6.5]), 'line'); ok('[2.0000, 3.5000, 5.0000, 6.5000]' in C['reading'], 'reading'); ok(6 * 4_000_000 == 24_000_000 and 1000 - 15 * 64 == 40 and len('_orig_mod.') == 10, 'sums')
# reading and guards
ok(C['reading'].count('PyTorch has read') == 1, 'read once'); r = C['guards'].split('\n'); ok(['again' in l for l in r] == [True, False, True, True, True, False], 'guards'); G = C['gpt']; ok(G['nodes']['call_function'] + G['nodes']['call_method'] == 101 and G['graphs'] == 1, '101'); says('one list of 101 operations')
N = G['new readings']; ok(N['after an update'] == 0 and N['after eval()'] == 0 and N['under no_grad'] == 1, 'new readings'); ok(G['largest difference, scores'] <= 1e-6 and 2.9e-7 < G['largest difference, slopes'] <= 3.04e-7 and G['same tensors'] and G['dropout'] != G['dropout, compiled'], 'differences'); says('0.000001', '0.0000003')
# fusion
for w in ('tmp3 = tmp0 * tmp2', 'tmp6 = tmp3 + tmp5', 'tmp9 = tmp6 / tmp8', 'float>(3.0)', 'float>(1.0)', 'float>(2.0)', '1000000L', '(16L)', 'num_threads(4)'): ok(w in C['generated'], w)
F = [[[float(v) for v in re.findall(r'\d+\.\d+', l)] for l in t.split('\n')] for t in C['fused']]; ok(len(F) == 5, 'five'); big = [t[5][0] / t[4][0] for t in F]; ok(.3 < min(big) and max(big) < .42, 'a third'); m = [t[2][0] for t in F]; k = [t[3][0] for t in F]; ok(f'{min(m):.2f}' == '0.06' and f'{max(m):.1f}' == '1.3' and f'{min(k):.2f}' == '0.02' and max(k) < .045, 'one million')
P = C['pieces of the forward pass']; i = [j for j, p in enumerate(P) if p == 'attention']; ok(len(i) == 4 and all(i[j + 1] - i[j] == 8 for j in range(3)), '8 pieces'); one = P[i[1] - 2:i[2] - 2]; ok([('m' if p == 'matmul' else 'a' if p == 'attention' else 'f') for p in one] == list('fmamfmfm'), 'one block'); ok('add_native_layer_norm' in one[4] and 'gelu' in one[6], 'names')
Q = C['seconds']; ok(all(.1 < q['reading'] < .35 and abs(q['reading'] + q['forward'] - q['first forward']) < .1 and q['back'] < q['first backward'] and .8 < q['forward'] - q['of it Inductor'] < 1.2 for q in Q['cold']), 'reading is quick, and the parts add up'); ok(all(q['of it Inductor'] == 0 and q['first forward'] < 1 for q in Q['again']), 'the code comes from the folder')
# ordinary Python in the function, autograd's nodes, fresh memory, the CPU's share of matmuls
L = [l.split(':')[-1].split() for l in C['python_in_it'].split('\n')]; ok(L[0] == ['2'] * 10 and L[1] == ['1'] * 10 and L[2] == list('12345678') + ['8', '8'] and C['python_in_it'].startswith('* ' * 10) and L[3] == ['10'] and 'counter: 10' in C['python_in_it'], 'print, counter, self.k')
ok(C['record'].replace('torch::autograd::', '').split() == 'eager: DivBackward0 AddBackward0 MulBackward0 AccumulateGrad compiled: CompiledFunctionBackward AccumulateGrad'.split(), 'three nodes, one node')
W = C['fresh']; ok(all(q['pages'] == 2931 and q['ms'] > .9 for q in W['always fresh']) and all(q['pages'] == 0 and q['ms'] < .1 for q in W['given back never']), 'fresh memory'); ok(.75 < C['share of matmuls and attention'] < .86, 'four fifths'); ok(960 == 15 * 64 and 400_000_000 == 4 * 100_000_000 and 3 * 1 / 2 == 1.5 and 137 == 101 + 3 * 17 - 12 - 4 + 1, 'sums, round 1'); says('list 1, your print, list 2', '2 or more', 'up to 8 versions')
# round 2: counters, shapes, the fixed price
R = C['rules']; q = R['counters']; ten = [1] * 10; up = list(range(1, 9)) + [8, 8]; ok(q == {'global, only counted': ten, 'global, also in the calculation': up, 'self.k += 1': up, 'self.k = 5': ten, 'buffer': ten, 'nn.Buffer': [2] * 10} and R['buffer counted to'] == 10, 'counters')
ok([[v for _, v in R['shapes'][k]] for k in ('one after the other', 'both at once', 'dimensions', 'dtype', 'Python value', 'small GPT')] == [[1, 1, 0, 1, 0, 0, 1, 0, 1, 1], [1, 1, 0, 0], [1, 1, 1, 0], [1, 1, 0], [1, 1, 0, 0], [1, 1, 0, 1, 0, 0, 0]], 'the rule for shapes'); says('(8, 64), then (4, 64), then (4, 32) cost a reading each, and (6, 16) nothing'); ok(page.count('Each dimension costs one compilation at its first change; after that every size from 2 on is free.') == 3, 'one rule, three places')
Z = C['fixed price']; ok(all(3.4 <= r[k][1] < 3.8 for r in Z for k in ('1', '3', '6', '18')) and all(.8 < r['nothing, compiled'] < .9 and abs(r['3'][0] - r['3'][1]) < .5 and 6 < r['18'][0] / r['18'][1] < 6.7 for r in Z), 'the fixed price'); says('9 to 24%', '8,000 to 25,000 steps')
for t in C['puzzle']: ok(t.count('3.8014 3.1879 3.1691 2.9408 3.0467') == 2, 'losses, CPU')
# the card: make_texts.py checks its own claims; here, that the page shows what it wrote and that nothing is left open
import subprocess, sys
T = json.load(open(H + '/texts.json')); ok(subprocess.run([sys.executable, '-B', H + '/make_texts.py'], capture_output=True).returncode == 0 and json.load(open(H + '/texts.json')) == T, 'texts.json is not from card.json')
flat = lambda t: re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>|\{\{|\|[^{}]*\}\}', '', t)))
for k, t in T.items():
    if isinstance(t, str): ok(flat(t) in sq, 'not on the page: texts.json ' + k)
ok('tc-open' not in raw, 'something is still open')
for i in (1, 2, 3):
    for w in ('cold', 'again'): ok(K[f'puzzle{i}'][w]['out'].count('3.8014 3.1879 3.1691 2.9408 3.0467') == 2, 'losses, card')
for r in K['same'].values(): d = max(abs(a - b) for a, b in zip(r['eager']['losses'], r['default']['losses'])); ok(0 < d < 1e-6, 'last bits')
print('numbers and claims checked:', n)
