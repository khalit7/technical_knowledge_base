"""Checks the world: every by-hand answer again with NumPy and with PyTorch, stages 0 to 5, the texts, the records.     python check_world.py     (about 5 seconds)"""
import hashlib, json, os
from fractions import Fraction as Fr
import numpy as np
import torch
import by_hand, ptw
torch.set_num_threads(4)
W, bad, done = ptw.HERE, [], 0


def ok(what, good):
    global done
    done += 1
    if not good:
        bad.append(what)


def near(a, b, tol=6e-5):          # rounded to 4 decimals in the record
    return np.allclose(np.array(a, dtype=float), np.array(b, dtype=float), atol=tol, rtol=0)


N = json.load(open(W + '/numbers.json'))
H, M, F = N['by_hand'], N['measured'], N['failures']
ok('numbers.json is up to date with by_hand.py', H == json.loads(json.dumps(by_hand.facts())))
frac = lambda m: [[float(Fr(v)) for v in row] for row in m]

# 1. by hand, with NumPy (stage 0's own function) and with PyTorch (autograd, optimiser)
s0, s1, s2, s3 = (ptw.stage(n) for n in ('stage0_numpy', 'stage1_tensors', 'stage2_autograd', 'stage3_module'))
ids = [H['characters'][c] for c in H['text']]
x, y = np.array([ids[0:4], ids[4:8]]), np.array([ids[1:5], ids[5:9]])
table = np.log(np.array(H['exp of the table'], dtype=float))
ok('ids', ids == H['ids'] and x.tolist() == H['x'] and y.tolist() == H['y'])
ok('table', near(table, H['table']))
p = np.exp(table) / np.exp(table).sum(1, keepdims=True)
ok('probabilities', near(p, frac(H['probabilities'])))
losses = -np.log(p[x, y])
ok('losses', near(losses.ravel(), H['losses']))
loss, slope = s0.loss_and_slope(table, x, y)
ok('loss, NumPy', near(loss, H['loss (mean of 8)']) and near(losses.mean(), loss))
ok('slopes, NumPy', near(slope, frac(H['slopes']), 1e-15))
bump = np.zeros((3, 3))
for i in range(3):
    for j in range(3):                                            # slopes a third way: move one score a little
        t = [table.copy(), table.copy()]
        t[0][i, j] += 1e-5; t[1][i, j] -= 1e-5
        bump[i, j] = (s0.loss_and_slope(t[0], x, y)[0] - s0.loss_and_slope(t[1], x, y)[0]) / 2e-5
ok('slopes, by moving each score', near(bump, slope, 1e-9))
new = table - H['step size'] * slope
q = np.exp(new) / np.exp(new).sum(1, keepdims=True)
ok('new table and probabilities', near(new, H['new table']) and near(q, H['new probabilities']))
ok('new losses', near(-np.log(q[x, y]).ravel(), H['new losses']) and near(-np.log(q[x, y]).mean(), H['new loss']))
model = s3.TableModel(3).double()
model.table.data = torch.tensor(table)
opt = torch.optim.SGD(model.parameters(), lr=H['step size'])
tx, ty = torch.tensor(x), torch.tensor(y)
scores, tl = model(tx, ty)
tl.backward()
ok('PyTorch: loss, slopes, shapes', near(tl.item(), H['loss (mean of 8)']) and near(model.table.grad.numpy(), slope, 1e-15) and [list(tx.shape), list(ty.shape), list(model.table.shape), list(scores.shape)] == [H['shapes'][k] for k in ('x', 'y', 'table', 'scores')])
model(tx, ty)[1].backward()
ok('PyTorch: backward twice', near(model.table.grad.numpy(), H['slopes after backward twice'], 1e-15))
model.table.grad /= 2
opt.step()
ok('PyTorch: one SGD step', near(model.table.detach().numpy(), new, 1e-14) and near(model(tx, ty)[1].item(), H['new loss']))
ok('pairs counted', [[sum(1 for a, b in zip(x.ravel(), y.ravel()) if (a, b) == (i, j)) for j in range(3)] for i in range(3)] == H['pairs counted'])
g = H['grid']
t = torch.tensor(g['values'], dtype=torch.float32)
n = t.numpy()
each = [s0.loss_and_slope(table, x[r:r + 1], y[r:r + 1])[1] for r in (0, 1)]
ok('two ranks', near(each[0], frac(H['slopes of rank 0, first window']), 1e-15) and near(each[1], frac(H['slopes of rank 1, second window']), 1e-15) and near((each[0] + each[1]) / 2, slope, 1e-15))
ok('grid', list(t.stride()) == g['strides, elements'] and list(n.strides) == g['strides, bytes'] and t.untyped_storage().nbytes() == g['bytes'] and list(t.T.stride()) == g['transposed strides, elements'] and list(t.T.shape) == g['transposed shape'])
ok('grid, one element', t.flatten()[g['element [1, 2]']['place']] == g['element [1, 2]']['value'] == t[1, 2] and np.frombuffer(n.tobytes(), np.float32, 1, g['element [1, 2]']['byte'])[0] == 60)
ok('grid, transposed', t.T.reshape(-1).tolist() == g['transposed, read row by row'] and n.tobytes()[:4].hex(' ') == g['bytes of 10.0 (little-endian)'])
a = np.arange(1., 9.)
ok('broadcast', (a - a.reshape(8, 1)).shape == (8, 8) and ((a - a.reshape(8, 1)) ** 2).mean() == float(Fr(H['broadcast']['mean of squares, wrong'])))

o1 = H['one position alone, e then h']
sc = torch.tensor(o1['score'], dtype=torch.float64, requires_grad=True)
ex = sc.exp(); share = ex / (ex + 4); lone = -share.log()
sl1 = torch.autograd.grad(lone, (sc, ex, share))
ok('one position alone', near([ex.item(), share.item(), lone.item()], [o1['exp'], o1['share'], o1['loss']], 3e-4) and near([v.item() for v in sl1], [o1[k] for k in ('slope of the score', 'slope of the exp', 'slope of the share')], 1e-3))
wide = torch.arange(1., 9.).view(8, 1).expand(8, 8)
ok('stretching uses no memory', wide.stride() == (1, 0) and wide.untyped_storage().nbytes() == 32)

# 2. no two answers equal by accident; no two sizes the same
sl = [abs(v) for r in H['slopes, decimal'] for v in r]
ok('nine slopes, nine sizes', len(set(sl)) == 9)
pair_p = {(int(a), int(b)): float(p[a, b]) for a, b in zip(x.ravel(), y.ravel())}
ok('five pairs, five probabilities', len(pair_p) == len({round(v, 9) for v in pair_p.values()}) == 5)
ok('batch, time, vocabulary differ', len(set(H['shapes']['scores'])) == 3)
ok('rows are used 5, 1 and 2 times', [sum(r) for r in H['pairs counted']] == [5, 1, 2])

# 3. the stages
runs = [s.train()[1] for s in (s0, s1, s2, s3)]
ok('stages 0 to 3 have the same losses', all(np.allclose(runs[0], r, atol=2e-6, rtol=0) for r in runs[1:]))
ok('stage 0 as recorded', all(near(runs[0][int(k)], v) for k, v in M['first page, table']['stage0'].items()))
model, rng = s3.TableModel(43), np.random.default_rng(0)
opt, sgd = torch.optim.SGD(model.parameters(), lr=10), []
for _ in range(300):
    opt.zero_grad(); l = model(*s1.batch(rng))[1]; l.backward(); opt.step(); sgd.append(l.item())
ok('torch.optim.SGD does what stage 3 writes out', np.allclose(sgd, runs[3], atol=2e-6, rtol=0))
s4, s5 = ptw.stage('stage4_loop'), ptw.stage('stage5_loader')
torch.use_deterministic_algorithms(True)
m, o, gen = s4.new_run()
l4 = s4.run(m, o, gen, 1000)
ok('stage 4 as recorded', all(near(l4[int(k)], v) for k, v in M['stage4']['loss'].items()) and near(s4.evaluate(m), M['stage4']['validation']['1000']))
ok('stage 5 equals stage 4, bit for bit', s5.train(1000)[1] == l4 and s5.train(50, workers=0)[1] == l4[:50])
gap = M['NumPy against PyTorch, largest difference in 300 steps']
ok('NumPy against PyTorch', gap['float64']['slope'] < 1e-14 and gap['float32']['slope'] < 1e-6)
ok('small GPT: size', ptw.count_params(__import__('model').make_model()) == M['stage6, first page']['parameters'] == 3186944)

# 4. the texts and the records
first, text = ptw.first_page(), ''.join(ptw.book())
ok('book.txt', hashlib.sha256(text.encode()).hexdigest() == '5d8ff993facb0fbf3e7fb546fc0fc4c8db6563ded8e135208db7624f634e3260' and text.startswith(first))
ok('validation text has no new character', set(ptw.book()[1]) <= set(ptw.book()[0]))
import glob
want = {os.path.basename(f)[:-3] for f in glob.glob(W + '/failures/f*.py')} - {'f09_timer_gpu'} | {'two_ranks', 'hang'}
ok('every failure recorded', want <= set(F))
ok('recorded on the torch that runs here', N['torch of the failures'] == M['torch'] == torch.__version__)
home, user = os.path.expanduser('~'), os.path.basename(os.path.expanduser('~'))
files = [os.path.join(d, f) for d, _, fs in os.walk(W) for f in fs if '__pycache__' not in d and not f.endswith('.png')]
for f in files:
    s = open(f, encoding='utf-8').read()
    ok('a home path, user name or em-dash in ' + os.path.relpath(f, W), not any(w in s for w in (home, user, chr(0x2014), 'tech_knowledge_base' + '_topic2')))
for b in bad:
    print('PROBLEM', b)
print(('FAIL' if bad else 'OK') + f': {done} checks, {len(files)} files read, {len(bad)} problems')
raise SystemExit(bool(bad))
