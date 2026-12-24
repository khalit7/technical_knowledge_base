"""Numbers and claims written in the text and in the figures of lesson 2, against l2.json, the world's by_hand.py, and by hand. usage: python lesson2/check_numbers.py"""
import html, json, math, os, re, sys
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l2.json')); V = D['eval']; P = D['programs']; n = 0
sys.path.insert(0, H + '/../../../src/world'); from by_hand import facts
W = facts(); page = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', open(H + '/../../index.html').read(), flags=re.S))); sq = re.sub(r'\s+', '', page)
def ok(c, what):
    global n; n += 1; assert c, what
def says(*parts):
    for p in parts: ok(re.sub(r'\s+', '', p) in sq, 'not on the page: ' + p)
near = lambda a, b, t=6e-5: abs(a - b) < t
nums = lambda s: [float(v) for v in re.findall(r'-?\d+\.\d*', s)]
# the puzzle
S = [[(p - q) ** 2 for p in range(1, 9)] for q in range(1, 9)]
ok(sum(map(sum, S)) == 672 and 672 / 64 == 10.5 and V['(guess - truth) ** 2']['value'] == S and P['puzzle']['out'] == 'tensor(10.5000)', '10.5')
often = [sum(abs(p - q) == d for p in range(8) for q in range(8)) for d in range(8)]; ok(often == [8, 14, 12, 10, 8, 6, 4, 2] and [o * d * d for d, o in enumerate(often)] == [0, 14, 48, 90, 128, 150, 144, 98], 'table of 672')
ok(sum((4.5 - k) ** 2 for k in range(1, 9)) / 8 == 5.25 == V['((torch.full((8,), 4.5) - truth) ** 2).mean()']['value'], '5.25'); ok(V['(guess == truth).float().mean()']['value'] == .125 and V['(guess == truth.squeeze(1)).float().mean()']['value'] == 1, 'accuracy')
ok('warning' not in V['((guess - truth) ** 2).mean()'] and 'warning' not in V['(guess - truth).abs().mean()'] and V['F.mse_loss(guess, truth)']['warning'] == V['F.l1_loss(guess, truth)']['warning'] and V['F.l1_loss(guess, truth)']['value'] == 2.625, 'warnings'); ok(V['torch.nn.Linear(5, 1)(one(8, 5))']['shape'] == [8, 1], 'layer')
T = json.load(open(H + '/train.json')); ok(len(T['runs']) == 6 and T['steps'] == 10000 and all(all(near(g, 4.5 if q['stretched'] else k + 1, .02) for k, g in enumerate(q['guesses'])) and near(q['loss'], 5.25 if q['stretched'] else 0, .001) for q in T['runs']), 'training')
ok('ValueError' in V['F.binary_cross_entropy(guess / 9, truth / 9)']['error'] and 'warning' not in V['F.poisson_nll_loss(guess, truth)'] and 'error' not in V['F.poisson_nll_loss(guess, truth)'] and D['warnings in 100 calls'] == 1, 'other losses')
ok(V['scores + torch.tensor([0.5, 0., 0.])']['shape'] == [2, 4, 3] and V['table + torch.tensor([0.5, 0., 0.])']['shape'] == [3, 3] and near(V['scores + torch.tensor([0.5, 0., 0.])']['value'][0][0][0], 1.5986), 'push')
ok(V['p[y == 0]']['shape'] == [5, 3] and V['grid[torch.tensor([False, True])]']['value'] == [[40, 50, 60]], 'mask over rows'); ok(V['p.gather(2, torch.zeros(1, 4, 1, dtype=torch.long))']['shape'] == [1, 4, 1] and V['torch.take_along_dim(p, torch.zeros(1, 4, 1, dtype=torch.long), dim=2)']['shape'] == [2, 4, 1], 'gather does not stretch')
ok(P['small_gather']['out'].replace(' ', '') == 'tensor([[0.3000],\n[0.2000],\n[0.3750]])' and P['total']['out'] == 'torch.Size([8, 8])' and V['(one(3, 3, 3) / one(3, 3, 3).sum(dim=-1))[..., 0]']['shape'] == [3, 3], 'small gather, total, assert')
c = [V['F.cross_entropy(%s, y.reshape(8))' % a]['value'] for a in ('scores.reshape(8, 3)', 'p.reshape(8, 3)', 'F.one_hot(y.reshape(8), 3).float()')]; ok(near(c[0], 1.3002) and near(c[1], 1.13) and near(c[2], .5514) and near(-math.log(math.e / (math.e + 2)), .5514), 'p given as scores'); says('1.1300', '0.5514')
v = V['-(torch.tensor([200., 0., 0.]).exp() / torch.tensor([200., 0., 0.]).exp().sum()).log()']['value']; ok(math.isnan(v[0]) and math.isinf(v[1]), 'nan and inf'); ok(V['torch.tensor([[1., 2., 3.]]) @ torch.tensor([[1., 0., 2.], [0., 1., 1.], [1., -1., 1.]])']['value'] == [[4, -1, 7]], 'lesson 0')
# the step
ok(all(near(a, b, 1.01e-4) for a, b in zip(nums(P['step']['out']), sum(W['new table'], []))) and near(1.7918 - 4 * .25, .7918, 1e-9), 'step')
# stretching
ok(V['row.expand(1000, 3).untyped_storage().nbytes()']['value'] == 12 == V['row.nbytes']['value'] and V['row.expand(1000, 3).nbytes']['value'] == 12000 and V['(grid + row).nbytes']['value'] == 24, 'bytes')
ok('error' in V['scores.exp() / scores.exp().sum(dim=-1)'] and V['scores + row']['shape'] == [2, 4, 3], 'batch'); ok('error' in V['row.clone().add_(grid)'] and 'error' not in V['grid.clone().add_(row)'], 'in place')
pw = [[1, 6, 3], [2, 1, 2], [3, 4, 1]]; s = [sum(r) for r in pw]; bad = [[v / s[j] for j, v in enumerate(r)] for r in pw]; good = [[v / s[i] for v in r] for i, r in enumerate(pw)]
ok(s == [10, 5, 8] and all(near(a, b) for a, b in zip(nums(P['rows']['out']), sum(bad + good, []))) and [round(sum(r), 4) for r in bad] == [1.675, .65, 1.225] and P['rows']['out'].endswith('False\nTrue'), 'rows')
ok(near(sum(-math.log(math.exp(q) / sum(math.exp(w) for w in row)) for q, row in [(good[a][b], good[a]) for a, b in zip(sum(W['x'], []), sum(W['y'], []))]) / 8, 1.13), '1.13 by hand'); ok('error' in V['(0.0 + torch.tensor(1.)).add_(one(8, 8))'], 'later (8, 8)')
# indexing
for e, t in (('grid[0:1]', [1, 3]), ('grid[:, 1:]', [2, 2]), ('grid[:, 1:9]', [2, 2]), ('grid[5:9]', [0, 3]), ('ids[:-1]', [8]), ('scores[..., 0]', [2, 4]), ('p[:, :, y]', [2, 4, 2, 4])): ok(V[e]['shape'] == t, e)
ok(math.isnan(V['grid[5:9].mean()']['value']), 'nan'); t = ''.join('ehs'[i] for i in V['ids[:-1]']['value']), ''.join('ehs'[i] for i in V['ids[1:]']['value']); ok(t == ('seehesee', 'eehesees'), 'pairs'); says('s e e h e s e e', 'e e h e s e e s')
ok(near(V['table[torch.tensor([-1])]']['value'][0][0], 1.0986) and 'error' in V['table[torch.tensor([3])]'], 'row -1')
# the picked numbers and the loss
from fractions import Fraction
right = [float(Fraction(v)) for v in W['probability given to the right character']]; ok(all(near(a, b) for a, b in zip(nums(P['pairs']['out']), right)) and all(near(a, b) for a, b in zip(nums(P['gather']['out']), right)), 'picked')
ok(all(near(a, b) for e in ('p[torch.arange(2)[:, None], torch.arange(4), y]',) for a, b in zip(sum(V[e]['value'], []), right)), 'pairs without flat')
o = nums(P['whole']['out']); ok(all(near(a, b) for a, b in zip(o, W['losses'] + [1.3002, 1.3002])) and len(o) == 10 and P['loop']['out'] == '1.3002', 'loss'); ok(near(-math.log(.6), .5108), 'one place')
ok(near((.9808 + 2.3026 + .9163 + .9808 + 2.3026) / 5, 1.4966) and near(V['losses[y == 0].mean()']['value'], 1.4966) and near(V['F.cross_entropy(scores.reshape(8, 3), torch.where(y == 0, y, -100).reshape(8))']['value'], 1.4966), 'masked')
ok(V['F.cross_entropy(torch.tensor([[200., 0., 0.]]), torch.tensor([0]))']['value'] == 0 and V['F.cross_entropy(torch.tensor([[200., 0., 0.]]), torch.tensor([1]))']['value'] == 200 and math.isinf(V['torch.tensor([200., 0., 0.]).exp()']['value'][0]), 'large scores')
for r in D['instructions']: says(f'{r[3]:,}', str(r[4]))
ok(D['instructions'][0][4] == D['instructions'][1][4], 'tensor count')
# matmul
A = [[1, 2, 0], [0, 1, 3]]; WW = [[1, 0, 2, 1], [0, 1, 1, 2], [2, 1, 0, 0]]; AW = [[sum(a[k] * WW[k][j] for k in range(3)) for j in range(4)] for a in A]; ok(AW == [[1, 2, 4, 5], [6, 4, 1, 2]] and nums(P['matmul']['out']) == sum(AW, []), 'matmul')
ok(8 * 64 * 43 == 22016 and 22016 * 256 == 5636096 == D['head']['multiplications'] and D['head']['weight'] == [43, 256] and D['head']['same as h @ W'], 'head'); says('22,016', '5,636,096')
for e, t in (('one(2, 4, 5) @ one(5, 3)', [2, 4, 3]), ('one(2, 4, 5) @ one(2, 5, 3)', [2, 4, 3]), ('one(2, 4, 5) @ one(1, 5, 3)', [2, 4, 3]), ('row @ row', []), ('A @ row', [2]), ('row @ W', [4])): ok(V[e]['shape'] == t, e)
for e in ('W @ A', 'A * W', 'A @ A', 'A.long() @ W', 'one(2, 4, 5) @ one(3, 5, 3)', 'one(2, 4, 5) @ one(4, 3)', 'one(2, 4, 5) @ torch.tensor(2.)', 'p.gather(2, y)', 'p[torch.arange(2), torch.arange(4), y]', 'grid[2]'): ok('error' in V[e], e)
for e in ('A @ W.double()', 'A.int() @ W.long()', 'A.half() @ W'): ok('same dtype' in V[e]['error'], e)
ok(V['torch.einsum("ik,kj->ij", one(2, 1), one(3, 4))'].get('value') == [[3.] * 4] * 2, 'einsum stretches a 1'); ok(D['mm inside'] == [[[8, 5], [5, 3]]], 'joined windows')
ok(V['str(torch.arange(1000.).expand(1000, 1000).stride())']['value'] == '(0, 1)' and V['row.repeat(1000, 1).untyped_storage().nbytes()']['value'] == 12000, 'step of 0, repeat'); ok('error' in V['torch.tensor(0.).add_(one(8, 8))'], 'total of shape ()')
ok('error' not in V['A.long() + A'] and P['einsum']['out'] == 'True\nTrue\nTrue', 'einsum')
# what the figures draw
fig = re.sub(r'(?<![\d])\.(?=\d)', '0.', open(H + '/../parts/51_js_ct_figs.js').read()); get = lambda k: json.loads(re.search(r'\b' + k + r'=(\[\[.*?\]\])', fig).group(1))
flat = lambda m: sum(m, []); ok(all(near(a, b, 1.01e-4) for k, m in (('SC', W['table']), ('NW', W['new table']), ('SL', W['slopes, decimal']), ('PR', good)) for a, b in zip(flat(get(k)), flat(m))), 'figure numbers')
ok(get('XS') == W['x'] and get('YS') == W['y'] and get('PW') == pw and get('AA') == A and get('WW') == WW, 'figure inputs'); ok(D['torch'] == '2.16.0+cu132', 'version'); print(n, 'checks, all right')
