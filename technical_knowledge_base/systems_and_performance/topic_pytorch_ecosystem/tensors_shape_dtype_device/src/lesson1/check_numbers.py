"""Numbers and claims written in the text and in the figures of lesson 1, against l1.json and gpu.json, and by hand. usage: python lesson1/check_numbers.py"""
import html, json, math, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l1.json')); G = json.load(open(H + '/gpu.json')); V = D['eval']; n = 0
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', open(H + '/../../index.html').read(), flags=re.S))))
sq = page.replace(' ', '')
def ok(cond, what):
    global n; n += 1; assert cond, what
def says(*parts):
    for p in parts: ok(p.replace(' ', '') in sq, 'not on the page: ' + p)
same = lambda a, b: all(abs(p - q) < 6e-5 for p, q in zip(a, b)) and len(a) == len(b)
# the count of instructions
for k, a, b in D['instructions']: ok(a == 6 * k + 11 and b == 4, k); says(f'{k:,}', f'{a:,}')
says('8 × 6 + 11 = 59')
ok(D['list']['different objects'] == 3, 'objects')
# shapes and bytes
ok(D['programs']['dtype']['out'] == 'torch.int64 8 64\ntorch.float32 4 96', 'bytes'); ok(2 * 4 * 8 == 64 and 2 * 4 * 3 * 4 == 96 and 8 * 64 * 43 == 22016 and 3186944 * 4 == 12747776 and 8 * 64 * 8 == 4096, 'products')
says('= 64 bytes', '= 96 bytes', '22,016', '12,747,776', '4,096 bytes')
for e, t in [('torch.tensor([1, 2]) + torch.tensor([0.5, 0.5])', 'float32'), ('torch.tensor([1, 2]) * 2', 'int64'), ('torch.tensor([1, 2]) * 2.5', 'float32'), ('torch.tensor([1, 2]) / 2', 'float32'), ('x // 2', 'int64'), ('torch.tensor([1., 2.]) + torch.tensor([1., 2.], dtype=torch.float64)', 'float64'),
             ('torch.tensor([1., 2.]) + torch.tensor(1., dtype=torch.float64)', 'float32'), ('torch.tensor([1., 2.], dtype=torch.float16) + torch.tensor(1., dtype=torch.float64)', 'float16'), ('torch.tensor([True, False]) * 1.5', 'float32'), ('torch.tensor([1, 2.5])', 'float32'), ('torch.arange(4)', 'int64'), ('torch.zeros_like(x)', 'int64'), ('x + 0.5', 'float32')]: ok(V[e]['dtype'] == t, e)
ok(D['numpy']['dtype of np.array([1., 2.])'] == 'torch.float64', 'numpy'); ok(V['torch.tensor([3.0, -1.7]).long()']['value'] == [3, -1], 'cut'); ok(V['torch.tensor(16777217).float().long()']['value'] == 16777216, 'float32'); ok(V['torch.tensor([1, 2], dtype=torch.uint8) + 300']['value'] == [45, 46], 'uint8')
# message words
ok(all(w in V[e]['error'] for w, e in [('Long', 'x.mean()'), ('Int', 'F.cross_entropy(scores.reshape(8, 3), y.reshape(8).int())'), ('Float', 'F.cross_entropy(scores.reshape(8, 3), y.reshape(8).float())'), ('Double', 'F.cross_entropy(scores.reshape(8, 3), y.reshape(8).double())')]), 'names')
ok('a Tensor with 8 elements cannot be converted to Scalar' in V['x.item()']['error'], 'item'); says('a Tensor with 8 elements cannot be converted to Scalar')
ok('size of tensor a (3) must match the size of tensor b (4)' in V['torch.tensor([1, 2, 3]) + torch.tensor([1, 2, 3, 4])']['error'], 'sizes'); ok('Dimension out of range' in V['scores.sum(dim=3)']['error'], 'dim')
# reshape and permute
ch = 'ehs'; col = lambda m, j: ', '.join(ch[r[j]] for r in m)
p, r = V['x.permute(1, 0)']['value'], V['x.reshape(4, 2)']['value']; ok([col(p, 0), col(p, 1), col(r, 0), col(r, 1)] == ['s, e, e, h', 'e, s, e, e', 's, e, e, e', 'e, h, s, e'], 'windows'); says('s, e, e, h and e, s, e, e', 's, e, e, e and e, h, s, e')
# reductions
for d, s in ((0, [4, 3]), (1, [2, 3]), (2, [2, 4]), (-1, [2, 4])): ok(V[f'scores.sum(dim={d})']['shape'] == s, d)
ok(V['scores.sum()']['shape'] == [], 'all'); ok(same(V['torch.softmax(scores, dim=1)']['value'][0][0], [.6103, .5601, .1092]) and abs(V['torch.softmax(scores, dim=1).sum(dim=-1)']['value'][0][0] - 1.2796) < 6e-5 and abs(.6103 + .5601 + .1092 - 1.2796) < 1e-9, 'softmax'); ok(all(abs(v - 1) < 1e-6 for w in V['torch.softmax(by_hand, dim=-1).sum(dim=-1)']['value'] for v in w), 'softmax -1'); says('0.6103 + 0.5601 + 0.1092 = 1.2796')
# windows of 3 places, seeds, more promotion
ok(abs(V['F.cross_entropy(scores[:, :3], y[:, :3])']['value'] - 1.0510) < 5e-5 and abs(V['F.cross_entropy(scores[:, :3].reshape(6, 3), y[:, :3].reshape(6))']['value'] - 1.5547) < 5e-5 and abs(V['F.cross_entropy(scores[0, 0], y[0, 0])']['value'] - 1.3490) < 5e-5, 'T = V'); says('1.0510', '1.5547')
r6, r16 = [V[f'torch.randn({k}, generator=torch.Generator().manual_seed(0))[0]']['value'] for k in (6, 16)]; ok(abs(r6 - 1.5410) < 5e-5 and abs(r16 + 1.1258) < 5e-5, 'seeds'); says('1.5410', '−1.1258')
ok(V['torch.tensor([1, 2]) + torch.tensor(1., dtype=torch.float64)']['dtype'] == 'float64' and V['t[x.int()]']['shape'] == [2, 4, 3] and 'mask' in V['t[x.to(torch.uint8)]']['error'], 'types')
ok(abs(V['F.cross_entropy(hand[x].reshape(8, 3), y.reshape(8))']['value'] - 1.3002) < 5e-5 and D['programs']['scalar']['out'].startswith('tensor(1.3002)'), 'losses of lesson 0')
# the loss of the puzzle, by hand and from the runs
S = [[0, 2, 1], [1, 0, 1], [2, 3, 0]]; X = [[2, 0, 0, 1], [0, 2, 0, 0]]; Y = [[0, 0, 1, 0], [2, 0, 0, 2]]
one = lambda s, t: math.log(sum(map(math.exp, s))) - s[t]
right = [one(S[a], b) for u, w in zip(X, Y) for a, b in zip(u, w)]; wrong = []
for u, w in zip(X, Y):
    f = [v for a in u for v in S[a]]; wrong += [one([f[j], f[4 + j], f[8 + j]], w[j]) for j in range(4)]
ok(abs(sum(right) / 8 - 1.4498) < 5e-5 and abs(sum(wrong) / 8 - 1.2858) < 5e-5 and abs(right[0] - 1.3490) < 5e-5 and abs(wrong[0] - .8620) < 5e-5, 'losses')
ok(D['runs'][2]['out'] == 'tensor(1.4498)', 'run 3'); ok(abs(V['F.cross_entropy(scores.permute(0, 2, 1), y)']['value'] - 1.4498) < 5e-5 and abs(V['F.cross_entropy(scores.reshape(2, 3, 4), y)']['value'] - 1.2858) < 5e-5, 'ways')
ok(abs(math.exp(2) - 7.389) < 5e-4 and abs(math.exp(3) - 20.086) < 5e-4 and abs(7.389 / (7.389 + 20.086 + 1) - .2595) < 5e-5 and abs(-math.log(.2595) - 1.3490) < 1e-4, 'by hand'); says('0.2595', '1.3490', '0.8620', '1.2858', '1.4498')
f = [v for a in X[0] for v in S[a]]; ok([f[0], f[4], f[8]] == [2, 2, 1], 'column 0'); says('column 0 holds 2, 2, 1')
ok(abs(7.389 / (7.389 + 7.389 + 2.718) - .4223) < 5e-5 and abs(-math.log(.4223) - .8620) < 1e-4 and abs(7.389 / (7.389 + 1 + 1 + 2.718) - .6103) < 5e-5 and [S[a][0] for a in X[0]] == [2, 0, 0, 1], 'torn guess'); says('0.4223', '7.389 / (7.389 + 1 + 1 + 2.718) = 0.6103')
o = [[float(v) for v in re.findall(r'[\d.]+', l)] for l in D['programs']['one_place']['out'].split('\n')]; ok(same(o[0], right[:4]) and same(o[1], wrong[:4]), 'one place')
ok('error' in V['torch.tensor([1, 2], dtype=torch.uint16) + torch.tensor([True, False])'] and abs(V['F.cross_entropy(scores.reshape(8, 3), y.reshape(8).to(torch.uint8))']['value'] - 1.4498) < 5e-5, 'uint')
ok(V['scores.reshape(2, 3, 4)[0]']['value'] == [[2, 3, 0, 0], [2, 1, 0, 2], [1, 1, 0, 1]], 'window 0 after the reshape'); says('2 3 0 0 2 1 0 2 1 1 0 1')
# what the figures draw
fig = open(H + '/../parts/51_js_ts_figs.js').read(); ok('S=[[2,3,0],[0,2,1],[0,2,1],[1,0,1]]' in fig and [S[a] for a in X[0]] == [[2, 3, 0], [0, 2, 1], [0, 2, 1], [1, 0, 1]], 'figure S')
ok('TAB=' + json.dumps(S).replace(' ', '') in fig, 'figure table'); ok([S[a][0] for a in X[0][:3]] == [2, 0, 0], 'place 0 of 3'); ok(f == [2, 3, 0, 0, 2, 1, 0, 2, 1, 1, 0, 1], 'order'); says('2, 3, 0 | 0, 2, 1 | 0, 2, 1 | 1, 0, 1'); ok(V['scores[0]']['value'][1][2] == 1, 'scores[0, 1, 2]')
# devices
E = G['eval']; ok(E['G[x]']['device'] == 'cuda:0' and E['G + t[0, 0]']['device'] == 'cuda:0' and 'error' in E['t[xg]'] and 'error' in E['G.numpy()'] and 'error' not in E['G.cpu().numpy()'], 'devices')
ok(G['programs']['device']['out'].split('\n')[:3] == ['cpu cuda:0', 'False', 'True'] and D['programs']['device']['out'].split('\n')[:3] == ['cpu cpu', 'True', 'True'], 'to'); ok(D['same'] == {'t.to("cpu") is t': True, 't.to(torch.float32) is t': True, 't.to(torch.float64) is t': False}, 'same'); ok(G['run 5']['out'].startswith('tensor(1.4498'), 'run 5')
ok(D['torch'] == G['torch'] == '2.16.0+cu132', 'version'); print(n, 'checks, all right')
