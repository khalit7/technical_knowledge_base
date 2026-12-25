"""Numbers and claims in the text and the figures of lesson 24: worked out by hand (no PyTorch) and against l24.json and defaults.json. usage: python3 -B lesson24/check_numbers.py"""
import html, json, math, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l24.json')); X = json.load(open(H + '/defaults.json')); M = json.load(open(H + '/more.json')); P, E, A, W = D['programs'], D['exact'], D['averages'], D['two']; n = 0
page = re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', ' ', open(H + '/../../index.html').read().split('id="t-read"')[1].split('id="t-adv"')[0]))); src = lambda f: open(f'{H}/code/{f}.py').read()
def ok(c, what):
    global n; n += 1; assert c, what
def says(*parts):
    for p in parts: ok(re.sub(r'\s+', '', p) in page, 'not on the page: ' + p)
near = lambda a, b, e: abs(a - b) < e
# the puzzle and the equal losses
L = lambda k: re.findall(r'loss (\S+)', P[k]); ok(L('mine') == L('with_accelerate') == L('with_lightning') == L('with_trainer 0') and len(L('mine')) == 6, 'four equal'); a, b = L('mine'), L('with_trainer')
ok(a[:2] == b[:2] and all(x != y for x, y in zip(a[2:], b[2:])) and a[5] == '1.7244' and b[5] == '1.6103', 'puzzle'); says('1.6103 against 1.7244')
ok(all(E[k] == [True, True] for k in ('mine again', 'Trainer, clip 0', 'Trainer, default, against own loop with clip 1.0', 'Accelerate', 'Lightning')), 'to the last bit')
ok(P['full'] == P['full_accelerate'] == P['full_trainer'] == P['full_lightning'] and P['full'].count('\n') == 2, 'four programs'); says('the full.py of section 1')
d = [m.group(1).replace(' ', '').split(',') for m in re.finditer(r'# ([\d, ]+)$', src('full'), re.M)]; ok({x for r in d for x in r} == {str(i) for i in range(1, 11)} and sum('3' in r for r in d) == 2, 'ten duties, two lines of duty 3')
# the clip
ok(math.hypot(3, 4) == 5 and (3 / 5, 4 / 5) == (.6, .8), '3 and 4'); g = E['length']; ok(len(g) == 150 and sum(v > 1 for v in g) == 145 == E['longer than 1'][0] and max(g) < 14 and [round(v, 2) for v in g[:3]] == [11.10, 2.82, 5.32], 'lengths'); ok(re.findall(r'length (\S+)', P['received']) == ['11.10', '2.82', '5.32', '1.00', '1.00', '1.00'], 'received'); says('145 of 150')
f = E['first three']; ok(f'{f[0][1]:.6f}' == '3.187931' and f'{f[1][1]:.6f}' == '3.187935', 'sixth digit')
m, s = (.9 * 1 + .1 * 2) / .19, (.95 * 5 + .05 * 4) / .0975; ok(near(.9 * 1 + .1 * 2, 1.1, 1e-9) and near(.95 * 5 + .05 * 4, 4.95, 1e-9) and near(m, 5.79, .005) and near(s, 50.8, .05) and near(math.sqrt(s), 7.13, .005) and near(m / math.sqrt(s), .81, .005) and near(1 - .9 ** 2, .19, 1e-9) and near(1 - .95 ** 2, .0975, 1e-9), 'AdamW by hand')
S = dict(re.findall(r'(\S+) +(\S+)', P['settings'])); ok(S['max_grad_norm'] == '1.0' and S['learning_rate'] == '5e-05' and S['weight_decay'] == '0.0' and S['seed'] == '42' and S['bf16'] == 'False' and S['warmup_steps'] == '0' and S['save_steps'] == '500' and near(6e-4 / 5e-5, 12, 1e-9), 'settings')
# one setting changed
z = {k: [p - q for p, q in zip(v['loss after'], X['mine']['loss after'])] for k, v in X.items() if k != 'mine'}; mean = lambda k: sum(z[k]) / 5; both = {k for k, v in z.items() if min(v) < 0 < max(v) and max(map(abs, v)) > .01}
ok(all(len(v) == 5 for v in z.values()) and both == {'betas .999', 'shuffled', 'bfloat16'} and all(max(map(abs, z[k])) < .01 for k in ('no decay', 'decay on all')), 'directions'); ok(round(mean('all of the Trainer'), 2) == .57 and round(mean('all, lr 6e-4'), 2) == .11 and mean('clip 1.0') < 0 < mean('linear to 0') and mean('step size 5e-5') == max(mean(k) for k in z if not k.startswith('all')), 'means'); says('ended higher by 0.57', 'step size, higher by 0.11')
ok(near(X['mine']['loss after'][0], E['probe'][0], 1e-9) and near(X['clip 1.0']['loss after'][0], E['probe'][1], 1e-9) and round(X['shuffled']['first'][0], 4) == 3.7871, 'the same trainings')
# two processes, stored format
ok(W['step size, plan kept'] == [6e-5, 1.2e-4, 1.8e-4] and W['step size, plan given to prepare'] == [6e-5, 1.8e-4, 3e-4], 'plan'); q = W['Lightning, order, 2 processes']; ok(q[0][:4] == [44, 417, 159, 355] and q[2] is True and W['Lightning, order, 2 processes, own sampler'][0][:4] == [0, 1, 2, 3], 'shuffles'); says('44, 417, 159, 355', '0.00006, 0.00018, 0.00030'); ok(re.findall(r'torch\.(\w+)', P['stored']) == ['bfloat16', 'float32'], 'stored')
# pieces
N = [124, 10, 90, 13]; ok(sum(N) == 237 and '[124, 10, 90, 13] in all 237' in P['pieces'] and near((1 / 40) / (1 / 237), 5.9, .05) and near((1 / 496) / (1 / 237), .48, .01) and 4 * 124 == 496 and 4 * 128 == 512 and 200 + 37 == 237, 'pieces')
ok(all(round(A[k][0], 3) == .591 for k in ('Accelerate', 'Lightning', 'Trainer, own model')) and A['Trainer, **kw'][0] == 0 == A['Accelerate, sum*4/N'][0] and '59.1%' in P['pieces'], 'who is away')
ok((1 + 1 + 1 + 4) / 4 == 1.75 and (1 + 4) / 2 == 2.5, 'four losses')
# PEFT and TRL
r8 = lambda a, b: 8 * (a + b); ok(768 * 256 == 196608 and r8(768, 256) == 8192 == 6144 + 2048 and r8(256, 256) == 4096 and r8(256, 1024) == 10240 and 4 * (8192 + 4096 + 10240 + 10240) == 131072 == 4 * 32768 and round(100 * 131072 / 3318016) == 4, 'LoRA by hand'); ok(P['lora'].startswith('learned: 131072 of 3318016') and 3186944 + 131072 == 3318016, 'LoRA'); r = [l.split() for l in P['trl_defaults'].split('\n')]; ok(r[0][1:] == ['5e-05', 'False', 'False', '1.0'] and r[1][1:] == ['2e-05', 'True', 'True', '1.0'] and r[2][1:] == r[3][1:] == ['1e-06', 'True', 'True', '1.0'] and all(l[-1] == 'True' for l in r[4:]) and near(5e-5 / 1e-6, 50, 1e-9), 'TRL')
t = json.load(open(H + '/titan.json')); ok(t['bfloat16']['stored'][0] == 'torch.float32' and t['bfloat16']['forward'] == dict(weight='torch.bfloat16', input='torch.bfloat16', autocast=False) and t['float32']['forward']['weight'] == 'torch.float32' and len(t['bfloat16']['steps']) == 10, 'torchtitan formats')
V = D['versions']; ok(V['torch'].startswith('2.16.0'), 'torch'); says(*(f'{V[k]}' for k in ('transformers', 'accelerate', 'lightning', 'trl', 'torchtitan')))
# round 1: more.json, the plan after loading, the counts in the libraries
F = M['first']; six = lambda k, s: f"{F[k]['loss'][s]:.6f}"
ok([six(k, 1) for k in ('own', 'clip', 'clip, small extra divided too', 'no decay')] == ['3.187931', '3.187935', '3.187931', '3.187927'] and six('own', 2) == '3.167831' and six('straight line over 10000', 2) == '3.167800' and six('decay on all', 1) == '3.187937', 'six digits'); says('3.187931 and 3.187935', '3.187927 without it, 3.187931 with it', 'the third is 3.167800 and not 3.167831')
four = lambda k: [round(v, 4) for v in F[k]['loss'][:3]]; ok(four('own') == four('straight line over 10000') == [3.8014, 3.1879, 3.1678] and four('no decay') == [3.8014, 3.1879, 3.1679], 'four digits hide it'); says('3.1679 without it, 3.1678 with it')
ok(M['Lightning, hook before the update'] == [None, 11.1, 2.82] and M['Lightning, on_before_optimizer_step'] == [11.1, 2.82, 5.32], 'Lightning hook'); says('11.10, then 2.82', '11.10, 2.82, 5.32')
ok(W['step size after loading, plan not registered'] == [6e-4, 1.2e-4, 1.8e-4] and W['step size after loading, plan registered'] == [6e-4] * 3, 'plan after loading'); says('They were 0.0006, 0.00012, 0.00018')
ok(near(10 / 11.1, .9, .001) and round(sum(mean(k) for k in ('clip 1.0', 'linear to 0', 'betas .999', 'no decay', 'shuffled')), 2) == .31, 'five other changes'); says('higher by 0.46', 'higher by 0.28'); ok(round(mean('step size 5e-5'), 2) == .46 and round(mean('linear to 0'), 2) == .28, 'two means')
ok('0.0% away' in P['count_accelerate'] and P['count_accelerate, processes left out'].endswith('50.0% away') and re.findall(r'[\d.]+%', P['count_accelerate, flag left out'])[0] == '47.2%' and all(re.findall(r'[\d.]+%', P[k])[:2] == ['59.1%', '0.0%'] for k in ('count_trainer', 'count_trainer 1 process')), 'counts'); says('they are half as long')
u, v = M['unequal pieces']['mean of means'], M['unequal pieces']['sum / count']; ok(round(sum(u) / 5, 2) == 2.32 and round(sum(v) / 5, 2) == 2.15 and all(p > q for p, q in zip(u, v)), 'unequal, trained'); says('2.32 with the mean of means, 2.15 with the right rule')
q = [round(sum(r[i] for r in M['LoRA']) / 3, 2) for i in range(3)]; ok(q == [1.67, .89, 1.49], 'LoRA trained'); says('1.67 after 150 steps, then 0.89 with all numbers and 1.49 with LoRA')
ok(P['full_lightning, its own clip'].endswith('2.06940') and P['full_lightning, its own clip, 32 bits'] == P['full, 32 bits'], 'Lightning clips in another order'); says('the last line is 2.06940 and not 2.06896')
ok(P['count_lightning'] == '0.0% away' and re.findall(r'[\d.]+%', P['count_trainer, each process its own count'])[1] == '56.8%', 'Lightning rule; own count'); says('56.8% away in our run', '(run: 0.0% away)')
# round 2: the four updates by hand; who takes the count and does not divide by it; Lightning's own clip
def two_updates(slopes):
    m = v = 0; out = []
    for i, g in enumerate(slopes, 1): m = .9 * m + .1 * g; v = .95 * v + .05 * g * g; a, b = m / (1 - .9 ** i), math.sqrt(v / (1 - .95 ** i)); out.append([round(x, 2) for x in (g, a, b, a / b)])
    return out
ok(two_updates([10, 2]) == [[10, 10, 10, 1], [2, 5.79, 7.13, .81]] and two_updates([10 / 11.10, 2 / 2.82]) == [[.9, .9, .9, 1], [.71, .8, .81, .99]], 'four updates'); says('second update, clip 0.71 0.80 0.81 0.99', 'first update, clip 0.90 0.90 0.90 1')
ln = [float(x) for x in re.findall(r'length ([\d.]+)', P['count_trainer'])]; ok(near(ln[2] / ln[0], 4, .02) and re.findall(r'count: (\w+)', P['count_trainer']) == ['False', 'True', 'True'], 'nobody divides'); says('four times as long as those of NamedOnly')
G = A['lengths']; ok(near(G['Trainer, compute_loss_func, a mean'] / G['Trainer, own model'], 4, .02), 'compute_loss_func with a mean')
ok(M['Lightning with its clip, on_before_optimizer_step'][0] == 11.1 and M['Lightning with its clip, after clip_gradients'] == [1.0] * 3, 'Lightning clip'); says('it still shows 11.10 at the first update'); ok(f"{F['straight line over 10000']['step size'][1]:.8f}" == '0.00059994', 'step size in full')
a, b = X['step size 5e-5']['loss after'], X['mine']['loss after']; ok([round(f(p - q for p, q in zip(a, b)), 2) for f in (min, max)] == [.34, .52], 'largest change'); says('+0.34 to +0.52')
ok(P['last group too short, no break'].count('away') == 1 and P['last group too short, no break'].endswith('slopes left: True') and P['last group too short, with break'].count('away') == 1 and P['last group too short, with break'].endswith('slopes left: False') and re.findall(r'count (\S+)', P['the count that the Trainer hands over'].split('Counts')[0]) == ['237.0'] * 4, 'short group, count handed over'); says('one update, and slopes left over', 'both of ours got 237')
print('checks', n, 'all right')
