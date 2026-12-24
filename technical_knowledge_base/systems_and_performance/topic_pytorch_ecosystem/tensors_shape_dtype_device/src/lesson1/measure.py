"""Everything that lesson 1 prints or counts, run on torch 2.16.0. Writes l1.json (what needs no GPU) or gpu.json.
  python -B measure.py        CPU only (the cards are hidden)
  python -B measure.py gpu    the parts with a GPU; needs the course's world on PYTHONPATH and its lock (ptw.use_card), see run_gpu.sh
Every program in code/ is run as a file of its own; its output, or the last line of its error, is what the page shows."""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); GPU = sys.argv[1:] == ['gpu']
if GPU:
    import ptw
    ptw.use_card()
else:
    os.environ['CUDA_VISIBLE_DEVICES'] = ''
import torch, torch.nn.functional as F
torch.set_num_threads(4)
assert torch.__version__.startswith('2.16.0'), torch.__version__


def program(text):
    """Run a program; its output, or output plus the error's last line."""
    r = subprocess.run([sys.executable, '-B', '-c', text], capture_output=True, text=True)
    err = [l for l in r.stderr.strip().split('\n') if l and not l.startswith(' ')]
    if r.returncode:                                     # the error is the last line that is not indented; the line that raised it is in the trace
        return {'out': r.stdout.rstrip('\n'), 'error': err[-1], 'line': [l for l in text.split('\n')][int([l for l in r.stderr.split('\n') if 'File "<string>"' in l][-1].split('line ')[1].split(',')[0]) - 1]}
    assert not r.stderr.strip(), r.stderr
    return {'out': r.stdout.rstrip('\n')}


def code(name): return open(f'{H}/code/{name}.py').read()


def swap(text, *pairs):
    for a, b in pairs:
        assert text.count(a) == 1, a
        text = text.replace(a, b)
    return text


FLOAT = ('scores = table[x]  ', 'table = table.float()\nscores = table[x]  ')
SHAPE = ('F.cross_entropy(scores, y)', 'F.cross_entropy(scores.reshape(8, 3), y.reshape(8))')
CUDA = ('table = table.float()', 'table = table.float().to("cuda")')


def say(expr, env):
    try:
        r = eval(expr, env)
        return {'value': r.tolist() if torch.is_tensor(r) and r.numel() < 30 else str(r), 'shape': list(r.shape) if torch.is_tensor(r) else None, 'dtype': str(r.dtype).replace('torch.', '') if torch.is_tensor(r) else None, 'device': str(r.device) if torch.is_tensor(r) else None}
    except Exception as e:
        return {'error': type(e).__name__ + ': ' + str(e).split('\n')[0]}


def env():
    x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]]); y = torch.tensor([[0, 0, 1, 0], [2, 0, 0, 2]])
    table = torch.tensor([[0, 2, 1], [1, 0, 1], [2, 3, 0]]); hand = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]]).log()
    return dict(torch=torch, F=F, x=x, y=y, table=table, t=table.float(), scores=table.float()[x], hand=hand, by_hand=hand[x], grid=torch.tensor([[10., 20., 30.], [40., 50., 60.]]))


def cpu():
    D = {'torch': torch.__version__, 'python': sys.version.split()[0]}
    f = code('first')
    D['runs'] = [program(f), program(swap(f, FLOAT)), program(swap(f, FLOAT, SHAPE))]
    D['run 4 without a GPU'] = program(swap(f, FLOAT, SHAPE, CUDA))
    D['programs'] = {n: program(code(n)) for n in ('list_and_tensor', 'shape', 'scalar', 'make', 'dtype', 'mask', 'reshape', 'device', 'reduce', 'one_place', 'last')}
    # instructions that Python itself executes for "which are 0?"
    M = sys.monitoring; M.use_tool_id(3, 'count')
    def count(fn, a):
        n = [0]; M.register_callback(3, M.events.INSTRUCTION, lambda c, o: n.__setitem__(0, n[0] + 1)); M.set_local_events(3, fn.__code__, M.events.INSTRUCTION); r = fn(a); M.set_local_events(3, fn.__code__, 0); return n[0], r
    def as_list(numbers): return [n == 0 for n in numbers]
    def as_tensor(ids): return ids == 0
    D['instructions'] = []
    for k in (8, 512, 143064):
        ids = torch.randint(0, 3, (k,)); a, ra = count(as_list, ids.tolist()); b, rb = count(as_tensor, ids); assert ra == rb.tolist()
        D['instructions'].append([k, a, b])
    l = [2, 0, 0, 1, 0, 2, 0, 0]
    D['list'] = {'bytes of the list': sys.getsizeof(l), 'bytes of one int': sorted({sys.getsizeof(v) for v in l}), 'different objects': len({id(v) for v in l})}
    E = env()
    exprs = ['torch.tensor([1, 2]) / 2', 'torch.tensor([1, 2]) * 2', 'torch.tensor([1, 2]) * 2.5', 'torch.tensor([1, 2]) + torch.tensor([0.5, 0.5])', 'torch.tensor([1., 2.]) * 2', 'torch.tensor([True, False]) + torch.tensor([1, 2])', 'torch.tensor([True, False]) * 1.5',
             'torch.tensor([1., 2.]) + torch.tensor([1., 2.], dtype=torch.float64)', 'torch.tensor([1., 2.]) + torch.tensor(1., dtype=torch.float64)', 'torch.tensor([1, 2], dtype=torch.uint8) + 300', 'torch.tensor([1., 2.], dtype=torch.float16) + torch.tensor([1., 2.], dtype=torch.bfloat16)',
             'torch.tensor([1., 2.], dtype=torch.float16) + torch.tensor(1., dtype=torch.float64)', 'x.add_(0.5)', 'x.mean()', 'x.float().mean()', 'hand[x.float()]', 'hand[x.int()]', 'torch.softmax(table, dim=-1)', 'F.cross_entropy(scores.reshape(8, 3), y.reshape(8).int())', 'F.cross_entropy(scores.reshape(8, 3), y.reshape(8).float())', 'F.cross_entropy(scores.reshape(8, 3), y.reshape(8).double())', 'F.cross_entropy(scores.reshape(8, 3), y.reshape(8), reduction="none")', 'F.cross_entropy(scores.reshape(2, 3, 4), y, reduction="none")', 'x + 0.5', 'x // 2', 'x.float() / 2', 'torch.arange(4)', 'x.max().item()',
             'x.reshape(3, 3)', 'x.reshape(4, 2)', 'x.permute(1, 0)', 'x.reshape(4, -1)', 'x.unsqueeze(0)', 'x.unsqueeze(1)', 'x.unsqueeze(-1)', 'torch.tensor([1, 2, 3]) + torch.tensor([1, 2, 3, 4])', 'scores + torch.zeros(5)',
             'F.cross_entropy(by_hand.reshape(8, 3), y.reshape(8))', 'F.cross_entropy(scores.permute(0, 2, 1), y)', 'F.cross_entropy(scores.reshape(2, 3, 4), y)', 'scores.reshape(2, 3, 4)[0]', 'scores[0]', 'scores.permute(0, 2, 1)[0]',
             'x.item()', 'scores.sum(dim=0)', 'scores.sum(dim=1)', 'scores.sum(dim=2)', 'scores.sum(dim=-1)', 'scores.sum()', 'scores.sum(dim=3)', 'scores.sum(dim=(0, 1))', 'torch.softmax(by_hand, dim=-1)', 'torch.softmax(by_hand, dim=-1).sum(dim=-1)', 'torch.softmax(by_hand, dim=1).sum(dim=-1)',
             'torch.tensor(16777217).float().long()', 'torch.tensor([3.0, -1.7]).long()', 'torch.zeros_like(x)', 'torch.full((2, 3), 0.5)', 'torch.full((2, 3), 7)', 'torch.tensor([[1, 2], [3]])', 'torch.tensor([1, 2.5])', 'torch.Tensor([1, 2])', 'torch.randn_like(x)', 'grid.max(dim=1)', 'grid.mean(dim=0)', 'grid.argmax(dim=1)', 't[x.to(torch.uint8)]', 't[x.int()]', 'torch.tensor([1, 2], dtype=torch.uint16) + torch.tensor([True, False])', 'F.cross_entropy(scores.reshape(8, 3), y.reshape(8).to(torch.uint8))', 'torch.softmax(scores, dim=1).sum(dim=-1)', 'torch.softmax(scores, dim=1)', 'F.cross_entropy(scores[0, 0], y[0, 0])', 'F.cross_entropy(scores[:, :3], y[:, :3])', 'F.cross_entropy(scores[:, :3].reshape(6, 3), y[:, :3].reshape(6))',
             'torch.tensor([1, 2]) + torch.tensor(1., dtype=torch.float64)', 'torch.tensor([1, 2], dtype=torch.uint16) + torch.tensor([1, 2])', 'torch.randn(6, generator=torch.Generator().manual_seed(0))[0]', 'torch.randn(16, generator=torch.Generator().manual_seed(0))[0]', 'F.cross_entropy(hand[x].reshape(8, 3), y.reshape(8))']
    D['eval'] = {}
    for e in exprs:
        D['eval'][e] = say(e, env())
    r = program(code('make').split('\n')[0] + '\nx = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])\nx += 0.5')
    D['eval']['x += 0.5'] = {'error': r['error']}
    import numpy as np
    D['numpy'] = {'dtype of np.array([1., 2.])': str(torch.from_numpy(np.array([1., 2.])).dtype)}
    D['same'] = {'t.to("cpu") is t': E['t'].to('cpu') is E['t'], 't.to(torch.float32) is t': E['t'].to(torch.float32) is E['t'], 't.to(torch.float64) is t': E['t'].to(torch.float64) is E['t']}
    names = ['bool', 'uint8', 'int8', 'int16', 'int32', 'int64', 'float16', 'bfloat16', 'float32', 'float64', 'complex64', 'complex128']; T = [getattr(torch, n) for n in names]
    D['promote'] = {'names': names, 'grid': [[str(torch.promote_types(a, b)).replace('torch.', '') for b in T] for a in T]}
    D['finfo'] = {n: {k: getattr(torch.finfo(getattr(torch, n)), k) for k in ('bits', 'eps', 'max', 'smallest_normal')} for n in ('float16', 'bfloat16', 'float32', 'float64')}
    D['bytes'] = {n: torch.zeros(1, dtype=getattr(torch, n)).element_size() for n in names}
    json.dump(D, open(H + '/l1.json', 'w'), indent=1); return D


def gpu():
    D = {'torch': torch.__version__, 'card': torch.cuda.get_device_name(0)}
    f = swap(code('first'), FLOAT, SHAPE, CUDA); D['run 4'] = program(f); D['run 5'] = program(swap(f, ('scores = table[x]  ', 'y = y.to("cuda")\nscores = table[x]  ')))
    D['programs'] = {n: program(code(n)) for n in ('device', 'last')}
    E = env(); E.update(G=E['t'].to('cuda'), xg=E['x'].to('cuda'))
    D['eval'] = {e: say(e, E) for e in ['G', 'G[x]', 't[xg]', 'G + t', 'G + t[0, 0]', 'G + torch.tensor(1.)', 'G * 2', 'G @ t', 'torch.stack([G, t])', 'G.numpy()', 'G.cpu().numpy()', 'G.sum().item()', 'G.to("cuda") is G', 't.to("cuda") is t', 'G.to(torch.float64)', 'F.cross_entropy(G[x].reshape(8, 3), y.reshape(8))', 'torch.zeros(3, device="cuda")']}
    D['randn'] = {d: [round(v, 4) for v in torch.randn(3, device=d, generator=torch.Generator(d).manual_seed(0)).tolist()] for d in ('cpu', 'cuda')}
    json.dump(D, open(H + '/gpu.json', 'w'), indent=1); return D


print(json.dumps(gpu() if GPU else cpu(), indent=1))
