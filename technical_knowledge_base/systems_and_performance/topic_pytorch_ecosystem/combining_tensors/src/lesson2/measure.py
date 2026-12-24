"""Everything that lesson 2 prints or counts, run on torch 2.16.0 on the CPU (the cards are hidden; nothing here needs one). Writes l2.json.
  python -B lesson2/measure.py
Every program in code/ is run as a file of its own; its output, or the last line of its error, is what the page shows."""
import json, os, subprocess, sys, warnings
os.environ['CUDA_VISIBLE_DEVICES'] = ''
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../../src/model'); sys.dont_write_bytecode = True
import torch, torch.nn.functional as F
torch.set_num_threads(4)
assert torch.__version__.startswith('2.16.0'), torch.__version__


def program(text):
    r = subprocess.run([sys.executable, '-B', '-c', text], capture_output=True, text=True)
    if r.returncode: return {'out': r.stdout.rstrip('\n'), 'error': [l for l in r.stderr.strip().split('\n') if l and not l.startswith(' ')][-1]}
    assert not r.stderr.strip(), r.stderr
    return {'out': r.stdout.rstrip('\n')}


def code(n): return open(f'{H}/code/{n}.py').read()
D = {'torch': torch.__version__, 'python': sys.version.split()[0], 'programs': {f[:-3]: program(code(f[:-3])) for f in sorted(os.listdir(H + '/code')) if f.endswith('.py')}}
drop = 'truth = truth.squeeze(1)                 # (8, 1) becomes (8,)\n'; assert drop in code('fixed')
D['programs']['fixed without the repair'] = program(code('fixed').replace(drop, ''))
assert {k for k, v in D['programs'].items() if 'error' in v} == {'refused', 'fixed without the repair'}

guess = torch.arange(1., 9.); truth = guess.reshape(8, 1); grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]]); row = torch.tensor([1., 2., 3.])
A = torch.tensor([[1., 2., 0.], [0., 1., 3.]]); W = torch.tensor([[1., 0., 2., 1.], [0., 1., 1., 2.], [2., 1., 0., 0.]])
x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]]); y = torch.tensor([[0, 0, 1, 0], [2, 0, 0, 2]]); ids = torch.tensor([2, 0, 0, 1, 0, 2, 0, 0, 2])
powers = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]]); table = powers.log(); scores = table[x]; p = torch.softmax(scores, dim=-1); losses = -p.gather(2, y.unsqueeze(2)).squeeze(2).log()
ENV = dict(globals()); one = lambda *s: torch.ones(*s)
ENV['one'] = one


def say(e):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        try:
            r = eval(e, dict(ENV)); t = torch.is_tensor(r); d = {'value': (r.tolist() if r.numel() < 70 else None) if t else r if isinstance(r, (int, float, bool)) else str(r)}
            if t: d['shape'] = list(r.shape)
        except Exception as ex: d = {'error': type(ex).__name__ + ': ' + str(ex).split('\n')[0]}
        if w: d['warning'] = str(w[0].message).split('\n')[0]
    return d


D['eval'] = {e: say(e) for e in '''((guess - truth) ** 2).mean()
(guess - truth) ** 2
(guess - truth).abs().mean()
F.mse_loss(guess, truth)
F.l1_loss(guess, truth)
F.binary_cross_entropy_with_logits(guess, truth / 9)
(guess == truth).float().mean()
(guess == truth.squeeze(1)).float().mean()
((torch.full((8,), 4.5) - truth) ** 2).mean()
guess.unsqueeze(1) - truth
torch.nn.Linear(5, 1)(one(8, 5))
grid + 1
row.expand(1000, 3).untyped_storage().nbytes()
row.expand(1000, 3).nbytes
row.nbytes
(grid + row).nbytes
grid + one(4)
scores.exp() / scores.exp().sum(dim=-1)
scores.exp() / scores.exp().sum(dim=-1, keepdim=True)
scores + row
grid[0:1]
grid[:, 1:]
grid[-1]
grid[2]
grid[:, 1:9]
grid[5:9]
grid[5:9].mean()
scores[..., 0]
scores[:, -1]
scores[1]
ids[:-1]
ids[1:]
losses[y == 0]
losses[y == 0].mean()
F.cross_entropy(scores.reshape(8, 3), torch.where(y == 0, y, -100).reshape(8))
table[torch.tensor([3])]
table[torch.tensor([-1])]
table[x[0]]
p[:, :, y]
p.gather(2, y)
p.reshape(8, 3).gather(1, y.reshape(8, 1))
p[torch.arange(2)[:, None], torch.arange(4), y]
p[torch.arange(2), torch.arange(4), y]
torch.take_along_dim(p, y.unsqueeze(2), dim=2)
W @ A
A * W
A @ A
A.long() @ W
A.long() + A
A @ row
A @ torch.tensor([1., 2.])
row @ W
row @ row
one(2, 4, 5) @ one(5, 3)
one(2, 4, 5) @ one(2, 5, 3)
one(2, 4, 5) @ one(1, 5, 3)
one(2, 4, 5) @ one(3, 5, 3)
one(2, 4, 5) @ one(4, 3)
one(2, 4, 5) @ torch.tensor(2.)
torch.einsum("ik,kj->ij", A, A)
torch.tensor([200., 0., 0.]).exp()
torch.tensor([200., 0., 0.]).exp() / torch.tensor([200., 0., 0.]).exp().sum()
F.cross_entropy(torch.tensor([[200., 0., 0.]]), torch.tensor([0]))
F.cross_entropy(torch.tensor([[200., 0., 0.]]), torch.tensor([1]))
row.clone().add_(grid)
grid.clone().add_(row)
A @ W.double()
A.int() @ W.long()
A.half() @ W
torch.einsum("ik,kj->ij", one(2, 1), one(3, 4))
str(torch.arange(1000.).expand(1000, 1000).stride())
row.repeat(1000, 1).untyped_storage().nbytes()
torch.tensor(0.).add_(one(8, 8))
F.binary_cross_entropy(guess / 9, truth / 9)
F.poisson_nll_loss(guess, truth)
scores + torch.tensor([0.5, 0., 0.])
table + torch.tensor([0.5, 0., 0.])
p[y == 0]
grid[torch.tensor([False, True])]
p.gather(2, torch.zeros(1, 4, 1, dtype=torch.long))
F.cross_entropy(scores.reshape(8, 3), y.reshape(8))
F.cross_entropy(p.reshape(8, 3), y.reshape(8))
F.cross_entropy(F.one_hot(y.reshape(8), 3).float(), y.reshape(8))
(0.0 + torch.tensor(1.)).add_(one(8, 8))
torch.take_along_dim(p, torch.zeros(1, 4, 1, dtype=torch.long), dim=2)
(one(3, 3, 3) / one(3, 3, 3).sum(dim=-1))[..., 0]
-(torch.tensor([200., 0., 0.]).exp() / torch.tensor([200., 0., 0.]).exp().sum()).log()
torch.tensor([[1., 2., 3.]]) @ torch.tensor([[1., 0., 2.], [0., 1., 1.], [1., -1., 1.]])'''.split('\n')}

# the warning of a loss in a loop: once for each line
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('default')
    for _ in range(100): F.mse_loss(guess, truth)
D['warnings in 100 calls'] = len(w)

# which product matmul really makes for a (2, 4, 5) with a (5, 3)
from torch.profiler import profile
with profile(record_shapes=True) as prof: one(2, 4, 5) @ one(5, 3)
D['mm inside'] = [e.input_shapes for e in prof.events() if e.name == 'aten::mm']

# the last layer of the small GPT is this product
from model import GPT, GPTConfig
m = GPT(GPTConfig()).eval(); h = torch.randn(8, 64, 256, generator=torch.Generator().manual_seed(0)); w = m.head.weight.detach()
D['head'] = {'weight': list(w.shape), 'same as h @ W': bool(torch.allclose(m.head(h), h @ w.permute(1, 0), atol=1e-5)), 'multiplications': 8 * 64 * 43 * 256}

# instructions that Python itself executes for the loss: three loops against one line per operation
import math
M = sys.monitoring; M.use_tool_id(3, 'count')
def count(fn, *a):
    n = [0]; M.register_callback(3, M.events.INSTRUCTION, lambda c, o: n.__setitem__(0, n[0] + 1)); M.set_local_events(3, fn.__code__, M.events.INSTRUCTION); r = fn(*a); M.set_local_events(3, fn.__code__, 0); return n[0], float(r)
def loop(table, x, y, B, T):
    total = 0.0
    for b in range(B):
        for t in range(T):
            scores = table[x[b][t]]
            powers = [math.exp(s) for s in scores]
            p = powers[y[b][t]] / sum(powers)
            total += -math.log(p)
    return total / (B * T)
def whole(table, x, y):
    scores = table[x]
    powers = scores.exp()
    p = powers / powers.sum(dim=-1, keepdim=True)
    right = p.gather(2, y.unsqueeze(2)).squeeze(2)
    return (-right.log()).mean()
D['instructions'] = []
g = torch.Generator().manual_seed(0)
for B, T, V, tb, a, b in ((2, 4, 3, table, x, y), (8, 64, 43, torch.randn(43, 43, generator=g), torch.randint(0, 43, (8, 64), generator=g), torch.randint(0, 43, (8, 64), generator=g))):
    n1, r1 = count(loop, tb.tolist(), a.tolist(), b.tolist(), B, T); n2, r2 = count(whole, tb, a, b); assert abs(r1 - r2) < 1e-5
    D['instructions'].append([B, T, V, n1, n2])
json.dump(D, open(H + '/l2.json', 'w'), indent=1); print(json.dumps(D, indent=0))
