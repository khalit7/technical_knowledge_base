"""Lesson 0's runs: the programs on the page (their printed lines go to <name>.out), hand slopes against backward() with one table and with two,
one number moved a little, the by-hand steps of section 3, and the counts of section 8. CPU only, about 20 seconds; writes l0.json.
usage: OMP_NUM_THREADS=4 PYTHONPATH=../world:../world/stages:../model <venv>/bin/python l0_runs.py   (from src/lesson0/)"""
import contextlib, io, json, math, os, shutil, sys, tempfile
from pathlib import Path
import numpy as np, torch
here = Path(__file__).resolve().parent
torch.set_num_threads(4)
work = tempfile.mkdtemp(); shutil.copy(here.parent / 'model/data.txt', Path(work) / 'alice.txt'); os.chdir(work); sys.path.insert(0, str(here))
import batches
OUT = {'torch': torch.__version__, 'numpy': np.__version__, 'programs': {}}


def run(name, change=()):
    """Run a program of the page (with lines changed for a measurement); returns its printed text and its variables."""
    src = (here / f'{name}.py').read_text()
    for old, new in change:
        assert src.count(old) == 1, (name, old); src = src.replace(old, new)
    batches.rng = np.random.default_rng(0); say, ns = io.StringIO(), {'KEEP': []}
    with contextlib.redirect_stdout(say): exec(compile(src, name, 'exec'), ns)
    return say.getvalue(), ns


for name in ('with_numpy', 'with_torch', 'two_numpy_unchanged', 'two_numpy_right', 'two_torch'):
    out, _ = run(name); (here / f'{name}.out').write_text(out)
    OUT['programs'][name] = {l.split()[1]: float(l.split()[-1]) for l in out.splitlines()}

# every slope of every step, by hand and by backward()
KN, KT = ('    # the update\n', '    KEEP.append(slope.copy())\n'), ('    # the update\n', '    KEEP.append(table.grad.numpy().copy())\n')
a, b = [np.array(run(n, [k])[1]['KEEP']) for n, k in (('with_numpy', KN), ('with_torch', KT))]
OUT['one table, 300 steps'] = {'largest difference of a slope': float(f'{np.abs(a - b).max():.1e}'), 'largest slope': round(float(np.abs(a).max()), 4)}
one = (a[0], b[0])
a, c, b = [np.array(run(n, [k])[1]['KEEP']) for n, k in (('two_numpy_unchanged', KN), ('two_numpy_right', KN), ('two_torch', KT))]
two = (a[0], b[0]); used = np.abs(a[0]).sum(1) > 0
wrong_sign = (np.sign(a[0]) != np.sign(b[0]))[used]
OUT['two tables, first step'] = {'numbers in the table': 1849, 'numbers in rows that the batch used': int(used.sum() * 43), 'of these, old hand slope has the wrong sign': int(wrong_sign.sum()),
                                 'largest difference, old hand slopes': round(float(np.abs(a[0] - b[0]).max()), 4), 'largest difference, right hand slopes': float(f'{np.abs(c[0] - b[0]).max():.1e}')}
DBL = [('table = torch.zeros(43, 43, requires_grad=True)', 'table = torch.zeros(43, 43, dtype=torch.float64, requires_grad=True)'), ('torch.tensor(small_random(), requires_grad=True)', 'torch.tensor(small_random(), dtype=torch.float64, requires_grad=True)')]
OUT['two_torch in float64'] = run('two_torch', DBL)[0].split()[-1]
scatter = {k: [[round(float(v) * 1e7) for v in m[used].ravel()] for m in pair] for k, pair in (('one', one), ('two', two))}
(here / 'scatter.json').write_text(json.dumps(scatter, separators=(',', ':')) + '\n')

# one number of the first table moved a little, with the second table in place
ch = batches.chars; batches.rng = np.random.default_rng(0); x, y = batches.batch(); S = batches.small_random().astype(float)


def loss(t):
    s = t[x] @ S; p = np.exp(s); p /= p.sum(1, keepdims=True); return -np.log(p[np.arange(512), y]).mean()


i, j = ch.index(' '), ch.index('!'); t = np.zeros((43, 43)); before = loss(t); t[i, j] = .1; after = loss(t)
OUT['move one number'] = {'row, column': [' ', '!'], 'loss before': round(before, 6), 'loss after raising it by 0.1': round(after, 6), 'measured slope': round((after - before) / .1, 4), 'old hand slope': round(float(a[0][i, j]), 4), 'backward': round(float(b[0][i, j]), 4)}

# other starts of the second table: one start is not a rule
def stale(S, right, steps=300, size=10):
    batches.rng = np.random.default_rng(0); t = np.zeros((43, 43)); S = S.copy(); n = np.arange(512)
    for k in range(steps):
        x, y = batches.batch(); s = t[x] @ S; p = np.exp(s - s.max(1, keepdims=True)); p /= p.sum(1, keepdims=True); l = -np.log(p[n, y]).mean(); e = p; e[n, y] -= 1; e /= 512; g = np.zeros((43, 43))
        if right: np.add.at(g, x, e @ S.T); S -= size * (t[x].T @ e)
        else: np.add.at(g, x, e)
        t -= size * g
    return round(float(l), 4)


R = lambda s: np.random.default_rng(s).normal(0, .1, (43, 43))
OUT['step 299, other starts'] = {'random, unchanged': [stale(R(s), 0) for s in range(2, 7)], 'random, right': [stale(R(s), 1) for s in range(2, 7)], 'nearly pass-through, unchanged': [stale(np.eye(43) + R(s), 0) for s in range(1, 7)], 'nearly pass-through, right': [stale(np.eye(43) + R(s), 1) for s in range(1, 7)]}

# section 3 by hand: the score of 'h' in row 'e' raised by 0.01, once where 'h' came and once where 'e' came
tot, up = 10., 6 * math.exp(.01); OUT['by hand'] = {'exp after': round(up, 4), 'sum after': round(up + 4, 4), 'h came: probability, loss before, loss after': [round(up / (up + 4), 4), round(-math.log(.6), 4), round(-math.log(up / (up + 4)), 4)], 'e came: probability, loss before, loss after': [round(1 / (up + 4), 4), round(-math.log(.1), 4), round(-math.log(1 / (up + 4)), 4)]}

# how the by-hand table and the page's table do with other step sizes; the lowest loss a table can reach on the nine characters; what the page's table has learned
def hand(t):
    p = np.exp(t[X9]); p /= p.sum(1, keepdims=True); l = -np.log(p[range(8), Y9]).mean(); g = p; g[range(8), Y9] -= 1; G = np.zeros((3, 3)); np.add.at(G, X9, g / 8); return float(l), G


X9, Y9 = [['ehs'.index(c) for c in s] for s in ('seehesee', 'eehesees')]; T9 = np.log([[1, 6, 3], [2, 1, 2], [3, 4, 1.]])
OUT['step sizes, by hand: loss after one step'] = {str(a): round(hand(T9 - a * hand(T9)[1])[0], 4) for a in (1, 4, 20)}
OUT['lowest loss on the nine characters'] = round(-(2 * math.log(.4) + math.log(.2) + 2 * math.log(.4)) / 8, 4)
OUT['step sizes, one table: loss at step 299'] = {}
for a in (1, 10, 300):
    batches.rng = np.random.default_rng(0); t = np.zeros((43, 43)); n = np.arange(512)
    for k in range(300):
        x, y = batches.batch(); s = t[x]; p = np.exp(s - s.max(1, keepdims=True)); p /= p.sum(1, keepdims=True); l = -np.log(p[n, y]).mean(); e = p; e[n, y] -= 1; g = np.zeros((43, 43)); np.add.at(g, x, e / 512); t -= a * g
        if a == 10 and k == 0: OUT['different characters in the first batch'] = len(set(x.tolist()))
    OUT['step sizes, one table: loss at step 299'][str(a)] = round(float(l), 4)
    if a == 10: q = np.exp(t[ch.index('h')]); after = [d for c, d in zip(batches.text, batches.text[1:]) if c == 'h']; OUT["after an 'h'"] = {"the table's probability of 'e'": round(float(q[ch.index('e')] / q.sum()), 4), "'e' on the page": after.count('e'), "all 'h' on the page": len(after)}
OUT['step 299, step size 0.1, unchanged'] = stale(batches.small_random().astype(float), 0, size=.1)
OUT['two_torch, step 299, by CPU threads'] = {}
for k in (1, 2, 3, 4): torch.set_num_threads(k); OUT['two_torch, step 299, by CPU threads'][str(k)] = float(run('two_torch')[0].split()[-1])
torch.set_num_threads(4)
OUT['step 29,999, step size 0.1, unchanged'] = stale(batches.small_random().astype(float), 0, steps=30000, size=.1)
batches.rng = np.random.default_rng(0); x, y = batches.batch(); t0, s0 = [torch.zeros(43, 43, requires_grad=True) for _ in range(2)]
torch.nn.functional.cross_entropy(t0[torch.from_numpy(x)] @ s0, torch.from_numpy(y)).backward(); OUT['both tables at 0: largest slopes'] = [float(t0.grad.abs().max()), float(s0.grad.abs().max())]
g = np.arange(1., 9.); OUT['the wrong loss in numpy'] = float(((g - g.reshape(8, 1)) ** 2).mean())

# section 8
try: np.zeros(3, device='cuda')
except ValueError as e: OUT['numpy on a card'] = f'{type(e).__name__}: {e}'
from model import GPTConfig, make_model
import torch.utils._python_dispatch
m = make_model(GPTConfig())


class Calls(torch.utils._python_dispatch.TorchDispatchMode):   # counts the calls that reach the kernels
    n = 0
    def __torch_dispatch__(self, f, types, args=(), kw=None): self.n += 1; return f(*args, **(kw or {}))


import torch.nn.functional as F
X = torch.randint(0, 40, (8, 64))
with Calls() as c1: o = m(X); o = o[0] if isinstance(o, tuple) else o; l = F.cross_entropy(o.flatten(0, 1), X.flatten())
with Calls() as c2: l.backward()
OUT['small GPT, operator calls'] = {'forward': c1.n, 'backward': c2.n}
P = list(m.parameters()); opt = torch.optim.AdamW(P)
xx = torch.zeros(1, 64, dtype=torch.long); m(xx, xx)[1].backward(); opt.step()
OUT['small GPT'] = {'tensors': len(P), 'numbers': sum(p.numel() for p in P), 'numbers AdamW keeps for them': sum(v.numel() for s in opt.state.values() for k, v in s.items() if v.dim() > 0)}
code = lambda f: [l for l in (here / f).read_text().splitlines() if l.strip() and not l.strip().startswith('#')]
base = (here / 'batches.py').read_text().split('\n\ndef small_random')[0]; b0 = [l for l in base.splitlines() if l.strip()]
OUT['lines of code'] = {'batches.py, without small_random': len(b0), 'with_numpy.py': len(code('with_numpy.py')), 'with_torch.py': len(code('with_torch.py'))}
(here / 'l0.json').write_text(json.dumps(OUT, indent=1) + '\n'); print(json.dumps(OUT, indent=1)); shutil.rmtree(work)
