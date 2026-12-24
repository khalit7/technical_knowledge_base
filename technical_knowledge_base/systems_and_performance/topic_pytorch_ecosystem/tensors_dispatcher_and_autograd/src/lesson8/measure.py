"""Everything that lesson 8 prints or counts, run on torch 2.16.0 without a GPU. Writes l8.json.   usage: python -B measure.py
Every program in code/ is run as a file of its own; its output, and the last line of its error if it has one, is what the page shows."""
import io, json, os, subprocess, sys, warnings
H = os.path.dirname(os.path.abspath(__file__)); os.environ['CUDA_VISIBLE_DEVICES'] = ''
import torch
torch.set_num_threads(4); warnings.simplefilter('ignore')
assert torch.__version__.startswith('2.16.0'), torch.__version__
D = {'torch': torch.__version__, 'python': sys.version.split()[0], 'programs': {}, 'eval': {}}
for f in sorted(os.listdir(H + '/code')):
    r = subprocess.run([sys.executable, '-B', f'{H}/code/{f}'], capture_output=True, text=True); p = {'out': r.stdout.rstrip('\n')}
    if r.returncode: p['error'] = [l for l in r.stderr.strip().split('\n') if l and not l.startswith(' ')][-1]
    else: assert not r.stderr.strip(), r.stderr
    assert ('error' in p) == (f == 'puzzle.py'), (f, r.stderr); D['programs'][f[:-3]] = p

GRID = lambda: torch.tensor([[10., 20., 30.], [40., 50., 60.]])
key = lambda t: t.untyped_storage().data_ptr()
grid = GRID(); y = torch.tensor([[0, 0, 1, 0], [2, 0, 0, 2]]); a = torch.arange(1_000_000.).reshape(1000, 1000)


def places(t):                       # where each element lies in its storage, in reading order, from the real addresses
    import itertools
    return [(t[i].data_ptr() - key(t)) // t.element_size() for i in itertools.product(*map(range, t.shape))]


# who shares, and what each result looks like
D['share'] = {}
for e in ['grid[0]', 'grid[1]', 'grid[1, 2]', 'grid[:, 1]', 'grid[:, 1:]', 'grid[:, ::2]', 'grid.t()', 'grid.transpose(0, 1)', 'grid.permute(1, 0)', 'grid.view(3, 2)', 'grid.view(6)', 'grid.unsqueeze(0)', 'grid.squeeze()', 'grid.expand(4, 2, 3)', 'grid.split(1)[1]', 'grid.detach()', 'torch.from_numpy(grid.numpy())',
          'grid.reshape(3, 2)', 'grid.reshape(6)', 'grid.flatten()', 'grid.contiguous()', 'grid.float()', 'grid.to("cpu")', 'grid.t().reshape(6)', 'grid.t().flatten()', 'grid.t().contiguous()', 'grid[:, 1:].reshape(4)', 'grid.to(torch.float64)',
          'grid[[0, 1]]', 'grid[grid > 0]', 'grid.clone()', 'grid + 0', 'grid.repeat(1, 1)', 'grid.flip(0)', 'torch.cat([grid])', 'torch.stack([grid])', 'torch.tensor(grid)', 'grid.t().view(3, 1, 2)', 'grid[:, 0].view(2, 1)']:
    t = eval(e); D['share'][e] = {'shares': key(t) == key(grid), 'itself': t is grid, 'is_view': t._is_view(), 'shape': list(t.shape), 'stride': list(t.stride()), 'offset': t.storage_offset(), 'contiguous': t.is_contiguous(), 'places': places(t) if t.dim() < 4 else None}
# does grid change?
D['change'] = {}
for s in ['row = grid[0]; row[1] = 0', 'row = grid[0]; row += 1', 'row = grid[0]; row = row + 1', 'rows = grid[[0]]; rows[0, 1] = 0', 'grid[[0]] = 0', 'grid[grid > 45] = 0', 'row = grid[0].clone(); row[1] = 0', 'flat = grid.reshape(6); flat[1] = 0', 'flat = grid.t().reshape(6); flat[1] = 0']:
    env = {'grid': GRID(), 'torch': torch}; exec(s, env); D['change'][s] = not torch.equal(env['grid'], GRID())
def add_one(x): x += 1
g = GRID(); add_one(g); D['function changes its input'] = not torch.equal(g, GRID())
# errors
for e in ['grid.t().view(6)', 'grid[:, 1:].view(4)', 'y[:, 1:].view(-1)', 'grid.t().view(2, 3)']:
    try: eval(e); raise SystemExit(e + ' did not fail')
    except RuntimeError as x: D['eval'][e] = {'error': 'RuntimeError: ' + str(x).split('\n')[0]}
D['y cut'] = y[:, 1:].reshape(-1).tolist()
# writing into a stretched tensor
D['wide'] = {}
for s in ['wide += 1', 'wide[0, 0] = 7', 'wide[0] = 7', 'wide = wide.clone(); wide += 1']:
    env = {'col': torch.tensor([[100.], [200.]])}; env['wide'] = env['col'].expand(2, 3)
    try: exec(s, env); D['wide'][s] = {'wide': env['wide'].tolist(), 'col': env['col'].tolist()}
    except RuntimeError as x: D['eval'][s] = {'error': 'RuntimeError: ' + str(x).split('\n')[0]}; D['wide'][s] = 'error'; assert env['col'].tolist() == [[100.], [200.]]
col = torch.tensor([[100.], [200.]]); D['broadcast_tensors'] = [list(t.stride()) for t in torch.broadcast_tensors(grid, col)]; D['broadcast shares'] = key(torch.broadcast_tensors(grid, col)[1]) == key(col)
D['guess, truth'] = [list(t.stride()) for t in torch.broadcast_tensors(torch.arange(8.), torch.arange(8.).reshape(8, 1))]
D['one row stretched'] = [a[0:1].clone().expand(1000, 1000).numel(), a[0:1].clone().expand(1000, 1000).untyped_storage().nbytes()]
D['repeat'] = [col.repeat(1, 3).tolist() == col.expand(2, 3).tolist(), col.repeat(1, 3).untyped_storage().nbytes()]
D['copy'] = {'grid.t().reshape(6)': grid.t().reshape(6).untyped_storage().nbytes(), 'a.t().reshape(1_000_000)': a.t().reshape(1_000_000).untyped_storage().nbytes()}
# strides of the usual shapes, and NumPy's in bytes
D['strides'] = {str(s): list(torch.zeros(s).stride()) for s in [(2, 3), (2, 4), (2, 4, 3), (8, 64, 43), (1000, 1000), (6,)]}; D['numpy strides'] = list(grid.numpy().strides)
# what the writes into wide call, and how each sees memory
from torch.utils._python_dispatch import TorchDispatchMode
class Names(TorchDispatchMode):
    def __torch_dispatch__(self, f, types, args=(), kw=None): seen.append([str(f), list(args[0].shape) if args and torch.is_tensor(args[0]) else None]); return f(*args, **(kw or {}))
D['wide calls'] = {}
for s in ['wide += 1', 'wide[0, 0] = 7', 'wide[0] = 7', 'wide.fill_(7)', 'wide[0, 0] += 1', 'wide[0] += 1', 'wide[0] = torch.tensor(7.)']:
    seen = []; env = {'torch': torch, 'wide': torch.tensor([[100.], [200.]]).expand(2, 3)}
    try:
        with Names(): exec(s, env)
        D['wide calls'][s] = [seen, 'no error']
    except RuntimeError as x: D['wide calls'][s] = [seen, str(x)[:21]]
turned = grid.t(); sc = torch.zeros(2, 4, 3); cl = torch.zeros(2, 3, 4, 5).to(memory_format=torch.channels_last)
D['more'] = {'turned.view(3, 1, 2)': list(turned.view(3, 1, 2).stride()), 'turned.clone().stride()': list(turned.clone().stride()), 'clones': {e: [list(eval(e).clone().stride()), eval(e).clone().is_contiguous()] for e in ['grid.t()', 'grid[:, 1:]', 'grid[:, 0]']}, 'grid[0:2] shares, grid[[0, 1]] shares': [key(grid[0:2]) == key(grid), key(grid[[0, 1]]) == key(grid)], 'same numbers': torch.equal(grid[0:2], grid[[0, 1]]), 'cut': list(sc.permute(0, 2, 1).view(2, 3, 2, 2).stride()), 'channels_last': list(cl.stride()), 'cl.view(2, 3, 20)': list(cl.view(2, 3, 20).stride())}
try: cl.view(2, 60); raise SystemExit('joined')
except RuntimeError as x: D['eval']['cl.view(2, 60)'] = {'error': 'RuntimeError: ' + str(x).split('\n')[0]}
import numpy as np
arr = np.arange(6.); p, q = torch.from_numpy(arr), torch.from_numpy(arr[1:]); q[0] = -1; D['from_numpy'] = {'same address': key(p) == key(q), 'p[1]': p[1].item()}
inf = None
with torch.inference_mode(): inf = torch.ones(2)
D['inference keys'] = str(torch._C._dispatch_keys(inf))
# cache lines of 64 bytes, from the real addresses
lines = lambda t: len({(t.data_ptr() + i * t.stride(0) * 4) // 64 for i in range(t.shape[0])}); assert a.data_ptr() % 64 == 0
D['lines'] = {'line size of this computer': int(subprocess.run(['getconf', 'LEVEL1_DCACHE_LINESIZE'], capture_output=True, text=True).stdout), 'a[0]': lines(a[0]), 'a[:, 0]': lines(a[:, 0]), 'a.t()[0]': lines(a.t()[0]), 'all of a': a.nbytes // 64, '(a.t() + 1).stride()': list((a.t() + 1).stride())}
# files
def size(t): f = io.BytesIO(); torch.save(t, f); return f
D['saved'] = {'a': size(a).getbuffer().nbytes, 'a[0]': size(a[0]).getbuffer().nbytes, 'a[0].clone()': size(a[0].clone()).getbuffer().nbytes, 'a[0] and a[1]': size([a[0], a[1]]).getbuffer().nbytes}
f = size([a[0], a[1]]); f.seek(0); p, q = torch.load(f); D['loaded'] = {'share': key(p) == key(q), 'bytes behind': p.untyped_storage().nbytes()}
# one row of scores kept from each of 1,000 batches (8 windows, 64 places, 43 scores)
def kept(clone):
    L = [];
    for _ in range(1000): s = torch.zeros(8, 64, 43); r = s[0, 0]; L.append(r.clone() if clone else r)
    return sum({key(t): t.untyped_storage().nbytes() for t in L}.values())
D['kept'] = {'views': kept(False), 'clones': kept(True)}
json.dump(D, open(H + '/l8.json', 'w'), indent=1); print(json.dumps({k: v for k, v in D.items() if k != 'share'}, indent=1))
