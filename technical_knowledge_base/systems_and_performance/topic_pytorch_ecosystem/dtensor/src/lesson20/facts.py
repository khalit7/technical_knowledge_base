"""Lesson 20's counts, on the CPU with gloo: what each change of placement sends, the MLP's four orders (forward and backward), a whole GPT with split MLPs, and small claims of the text. 2 or 4 ranks; rank 0 prints one line of JSON."""
import itertools, json, torch, torch.distributed as dist, torch.nn.functional as F
from collections import Counter
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.tensor import DTensor, Partial, Replicate, Shard, distribute_tensor
from torch.distributed.tensor.parallel import ColwiseParallel, RowwiseParallel, parallelize_module
from torch.distributed.fsdp import fully_shard
from common import FRWindow
from model import GPTConfig, get_batch, make_model, make_optimizer
dist.init_process_group('gloo'); r, w = dist.get_rank(), dist.get_world_size(); cfg = GPTConfig(); D = {}
def every(v): out = [None] * w; dist.all_gather_object(out, v); return out
def calls(f): q = FRWindow().start(); v = f(); return v, [[e['profiling_name'].replace('gloo:', ''), e['in_bytes'], e['out_bytes']] for e in q.stop()]
def tidy(c): return {f'{k} {i}>{o}': n for (k, i, o), n in Counter(map(tuple, c)).items()}
def tried(f):
    try: f(); return None
    except Exception as x: return f'{type(x).__name__}: {x}'.split('\n')[0]
here = lambda p: p.to_local() if isinstance(p, DTensor) else p
if w == 2:
    mesh = init_device_mesh('cpu', (2,)); R, P = [Replicate()], [Partial()]; S = lambda d: [Shard(d)]
    W = torch.tensor([[1., 2., 3., 4.], [3., 1., 2., -3.]]); x = torch.tensor([2., 1., -1., 3.]); y = distribute_tensor(W, mesh, S(1)) @ distribute_tensor(x, mesh, S(0))
    # changes of placement on one block's results (8, 64, 256); a Partial is made from two parts
    torch.manual_seed(1); t = torch.randn(8, 64, 256); make = {'S1': lambda: distribute_tensor(t, mesh, S(1)), 'S2': lambda: distribute_tensor(t, mesh, S(2)), 'R': lambda: distribute_tensor(t, mesh, R), 'P': lambda: DTensor.from_local(t * (.25 if r else .75), mesh, P)}
    to = {'S1': S(1), 'S2': S(2), 'R': R, 'P': P}; D['moves'] = {}
    for a, b in itertools.permutations(make, 2):
        d = make[a](); err = None; out, c = calls(lambda: tried(lambda: globals().__setitem__('z', d.redistribute(mesh, to[b]))))
        D['moves'][f'{a} to {b}'] = {'error': out, 'calls': c, 'right': None if out else torch.allclose(z.full_tensor(), t, atol=1e-6)}
    # W and x: other operations
    ops = {'cols @ x whole': lambda: distribute_tensor(W, mesh, S(1)) @ distribute_tensor(x, mesh, R), 'y.relu()': lambda: y.relu(), '2 * y': lambda: 2 * y, 'y + y': lambda: y + y, 'y + 1': lambda: y + 1, 'gelu': lambda: F.gelu(y), 'rows @ cut x': lambda: distribute_tensor(W, mesh, S(0)) @ distribute_tensor(x, mesh, S(0))}; D['ops'] = {}
    for k, f in ops.items(): v, c = calls(f); D['ops'][k] = [str(v.placements), every(v.to_local().tolist()), c]
    D['item'] = every([y[1].item(), y.sum().item(), y.full_tensor().tolist()]); D['wrong declaration'] = every(DTensor.from_local(y.to_local(), mesh, R).to_local().tolist()); D['mixed'] = tried(lambda: distribute_tensor(W, mesh, S(1)) @ x); torch.manual_seed(r); D['rank 0 decides'] = len({str(v) for v in every(distribute_tensor(torch.randn(3), mesh, R).to_local().tolist())}) == 1
    # the way back of one layer
    D['one layer'] = {}
    for how, wp, xp in (('results', 0, R), ('inputs', 1, S(2))):
        m = make_model(cfg).blocks[0].mlp.fc.weight.detach(); fw = torch.nn.Parameter(distribute_tensor(m, mesh, S(wp))); X = distribute_tensor(t, mesh, xp).requires_grad_(); o, f = calls(lambda: F.linear(X, fw)); kind = str(o.placements); g = torch.ones(8, 64, 1024)
        _, fin = calls(lambda: o.redistribute(mesh, R)); o2 = F.linear(X, fw).redistribute(mesh, R) if how == 'inputs' else F.linear(X, fw); s = (o2 ** 2).sum(); _, b = calls(lambda: s.backward()); _, fix = calls(lambda: X.grad.redistribute(mesh, xp)); D['one layer'][how] = {'forward': f, 'placement': kind, 'to Replicate': fin, 'backward': b, 'slope of the input': str(X.grad.placements), 'to have it': fix}
    # the MLP, four orders
    mlp = make_model(cfg).blocks[0].mlp; ref = F.linear(F.gelu(F.linear(t, mlp.fc.weight)), mlp.proj.weight); D['orders'] = {}
    for a, b in itertools.product((0, 1), (0, 1)):
        fw, pw = (torch.nn.Parameter(distribute_tensor(q.weight.detach(), mesh, S(d))) for q, d in ((mlp.fc, a), (mlp.proj, b))); X = distribute_tensor(t.clone(), mesh, R).requires_grad_()
        def fwd(): h = F.linear(X, fw); g = F.gelu(h); o = F.linear(g, pw); D['_p'] = [str(q.placements[0]) for q in (h, g, o)]; return o.redistribute(mesh, R)
        o, f = calls(fwd); _, k = calls(lambda: (o ** 2).sum().backward()); D['orders'][('results', 'inputs')[a] + ', ' + ('results', 'inputs')[b]] = {'forward': f, 'backward': k, 'placements': D.pop('_p'), 'right': torch.allclose(o.to_local(), ref, atol=1e-5)}
    lay = torch.nn.Linear(4, 2, bias=False); lay.weight.data.copy_(W); fully_shard(lay, mesh=mesh); lay(x[None] * (r + 1)).sum().backward(); D['fsdp'] = every([type(lay.weight.data).__name__, str(lay.weight.placements), lay.weight.to_local().tolist(), str(lay.weight.grad.placements), lay.weight.grad.to_local().tolist()]); D['fsdp in forward'] = []; lay.register_forward_hook(lambda m, *_: D['fsdp in forward'].append([type(m.weight.data).__name__, list(m.weight.shape)])); lay(x[None])
    tp = mesh
else: mesh = init_device_mesh('cpu', (2, 2), mesh_dim_names=('data', 'layer')); tp = mesh['layer']
# the whole small GPT with split MLPs; on 4 ranks FSDP2 over them
model = make_model(cfg); old = model.blocks[0].mlp.fc.weight
for b in model.blocks: parallelize_module(b.mlp, tp, {'fc': ColwiseParallel(), 'proj': RowwiseParallel()})
D['new parameter'] = model.blocks[0].mlp.fc.weight is not old
if w == 4:
    for b in model.blocks: fully_shard(b, mesh=mesh['data'])
    fully_shard(model, mesh=mesh['data'])
opt = make_optimizer(model); D['parts'] = {n: [list(p.shape), list(here(p).shape), str(p.placements) if isinstance(p, DTensor) else 'plain'] for n, p in model.blocks[0].named_parameters()}; D['held'] = every(sum(here(p).numel() for p in model.parameters())); D['losses'] = []; D['steps'] = []
for s in range(3):
    a, b = get_batch(cfg, s)
    if w == 4: k = mesh['data'].get_local_rank(); a, b = a.chunk(2)[k], b.chunk(2)[k]
    (_, l), f = calls(lambda: model(a, b)); _, k = calls(l.backward); opt.step(); opt.zero_grad(); D['steps'].append({'forward': tidy(f), 'backward': tidy(k)}); m = l.detach().clone(); dist.all_reduce(m); D['losses'].append(round(m.item() / w, 6))
one = make_model(cfg); o1 = make_optimizer(one); D['one process'] = []
for s in range(3): l = one(*get_batch(cfg, s))[1]; l.backward(); o1.step(); o1.zero_grad(); D['one process'].append(round(l.item(), 6))
with torch.no_grad(): D['one process, new text'] = one(*get_batch(cfg, 99))[1].item()
if r == 0: print(json.dumps(D))
dist.destroy_process_group()
