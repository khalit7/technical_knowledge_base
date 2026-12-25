"""Lesson 20's second record, on the CPU with gloo: one cut layer between whole tensors and between slices (messages forward and backward), what PyTorch chooses before an operation, item() on slices, copies that start different, saving, a layer made in slices, and (4 ranks) what a rank borrows when FSDP2 lies over split layers. Rank 0 prints one line of JSON."""
import json, os, shutil, torch, torch.distributed as dist, torch.nn as nn, torch.nn.functional as F
import torch.distributed.checkpoint as dcp
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.tensor import DTensor, Partial, Replicate, Shard, distribute_tensor
from torch.distributed.tensor.parallel import ColwiseParallel, RowwiseParallel, parallelize_module
from torch.distributed.fsdp import fully_shard
from common import FRWindow
from model import GPTConfig, get_batch, make_model, make_optimizer
dist.init_process_group('gloo'); r, w = dist.get_rank(), dist.get_world_size(); cfg = GPTConfig(); D = {}
def every(v): out = [None] * w; dist.all_gather_object(out, v); return out
def calls(f): q = FRWindow().start(); v = f(); return v, [[e['profiling_name'].replace('gloo:', ''), e['in_bytes'], e['out_bytes']] for e in q.stop()]
def tried(f):
    try: f(); return None
    except Exception as x: return f'{type(x).__name__}: {x}'.split('\n')[0]
here = lambda p: p.to_local() if isinstance(p, DTensor) else p
plan = lambda: {'fc': ColwiseParallel(), 'proj': RowwiseParallel()}
def cut(m, mesh):
    for b in m.blocks: parallelize_module(b.mlp, mesh, plan())
    return m
if w == 2:
    mesh = init_device_mesh('cpu', (2,)); R, P, S = Replicate(), Partial(), Shard; put = lambda t, p: distribute_tensor(t, mesh, [p])
    # one Linear (256 to 1,024) as an ordinary module; texts of one batch. whole: ordinary whole tensors in and out. slices: cut results handed on, cut inputs arriving cut
    torch.manual_seed(3); t = torch.randn(8, 64, 256); ref = nn.Linear(256, 1024); D['one layer'] = {}
    for name, style, arrives in (('results, whole', ColwiseParallel(output_layouts=R), t), ('results, slices', ColwiseParallel(), t), ('inputs, whole', RowwiseParallel(input_layouts=R), t), ('inputs, slices', RowwiseParallel(), t.chunk(2, 2)[r])):
        l = nn.Linear(256, 1024); l.load_state_dict(ref.state_dict()); parallelize_module(l, mesh, style); X = arrives.clone().requires_grad_(); o, f = calls(lambda: l(X)); _, b = calls(lambda: o.square().sum().backward()); Y = t.clone().requires_grad_(); ref.zero_grad(); ref(Y).square().sum().backward()
        want = Y.grad if X.shape == Y.shape else Y.grad.chunk(2, 2)[r]; W = l.weight.grad; D['one layer'][name] = {'forward': f, 'backward': b, 'slopes right': all(every(torch.allclose(X.grad, want, rtol=1e-4, atol=1e-3))), 'weight slopes': str(W.placements), 'weight slopes right': all(every(torch.allclose(W.to_local(), ref.weight.grad.chunk(2, W.placements[0].dim)[r], rtol=1e-4, atol=1e-2)))}
    l = nn.Linear(256, 1024); l.load_state_dict(ref.state_dict()); parallelize_module(l, mesh, RowwiseParallel(output_layouts=S(-1))); X = t.chunk(2, 2)[r].clone().requires_grad_(); o, f = calls(lambda: l(X)); _, b = calls(lambda: o.square().sum().backward()); D['inputs, slices in and out'] = {'shape': list(o.shape), 'forward': f, 'backward': b}
    # section 1's layer cut by its inputs: the same calculation after the sum on both ranks, and a loss doubled on rank 1
    def back(factor):
        q = put(torch.tensor([[1., 2., 3., 4.], [3., 1., 2., -3.]]), S(1)).requires_grad_(); X = put(torch.tensor([2., 1., -1., 3.]), S(0)).requires_grad_(); z = (q @ X).redistribute(mesh, [R]).to_local(); _, c = calls(lambda: ((z * torch.tensor([1., 2.])).sum() * factor).backward()); return every(X.grad.to_local().tolist()), c
    D['same after the sum'] = back(1); D['doubled on rank 1'] = back(1 + r)
    # which change PyTorch makes: a sum into relu; a second relu; slices asked for first
    part = lambda: DTensor.from_local(t * (.25 if r else .75), mesh, [P]); y = part(); D['choice'] = {}
    for k, f in {'relu': lambda: y.relu(), 'second relu': lambda: y.relu(), 'slices first': lambda: y.redistribute(mesh, [S(2)]).relu()}.items(): o, c = calls(f); D['choice'][k] = [str(o.placements), c]
    D['y after relu'] = str(y.placements)
    proj = torch.randn(256, 1024)
    for texts in (8, 4, 2, 1): g = put(torch.randn(texts, 64, 1024), S(2)); q = put(proj, S(0)); o, c = calls(lambda: F.linear(g, q)); D['choice'][f'proj by results, {texts} texts'] = [str(o.placements), c]
    for shape in ((4, 6), (8, 64, 256)): s = put(torch.randn(shape), S(len(shape) - 1)); D['choice'][f'softmax {shape}'] = str(s.softmax(-1).placements); D['choice'][f'layer_norm {shape}'] = str(F.layer_norm(s, shape[-1:]).placements)
    s = put(torch.randn(4, 4), S(0)); D['plain number'] = [tried(lambda: s * 2.), tried(lambda: s * torch.ones(1)), tried(lambda: s * torch.ones(4))]; D['trace'] = str(torch.trace(s).placements); D['kinds'] = [str(put(torch.tensor([13., -4.]), S(0)).max().placements), str(put(torch.tensor([13., -4.]), S(0)).mean().placements)]
    i = put(torch.tensor([13., -4.]), S(0)); D['item on slices'] = every([i.sum().item(), i[1].item(), i.sum().full_tensor().item()]); D['declare Partial'] = tried(lambda: put(torch.ones(2), P))
    # copies that are whole on both ranks: equal start, different start
    def train(differ):
        m = make_model(cfg)
        if differ: torch.manual_seed(100 + r); [p.data.add_(torch.randn_like(p) * .01) for p in m.parameters()]
        cut(m, mesh); o = make_optimizer(m); losses = []
        for s in range(3): l = m(*get_batch(cfg, s))[1]; l.backward(); o.step(); o.zero_grad(); losses.append(round(l.item(), 4))
        v = torch.cat([p.detach().flatten() for p in m.parameters() if not isinstance(p, DTensor)]); both = [torch.empty_like(v) for _ in range(2)]; dist.all_gather(both, v); return m, {'copies equal': torch.equal(*both), 'losses': every(losses)}
    m, D['equal start'] = train(False); D['different start'] = train(True)[1]
    # saving, parameters only: into another split model and into a whole one
    ck = os.environ['DST_SCRATCH'] + '/ck'; dcp.save({'model': m.state_dict()}, checkpoint_id=ck); n = make_model(cfg); [p.data.zero_() for p in n.parameters()]; s = {'model': cut(n, mesh).state_dict()}; dcp.load(s, checkpoint_id=ck); one = make_model(cfg); [p.data.zero_() for p in one.parameters()]; q = {'model': one.state_dict()}; dcp.load(q, checkpoint_id=ck)
    D['saved'] = [all(torch.equal(here(a), here(b)) for a, b in zip(m.parameters(), n.parameters())), all(torch.equal(a.full_tensor() if isinstance(a, DTensor) else a, b) for a, b in zip(m.parameters(), one.parameters()))]
    dist.barrier(); r == 0 and shutil.rmtree(ck)
else:
    mesh = init_device_mesh('cpu', (2, 2), mesh_dim_names=('data', 'layer')); m = cut(make_model(cfg), mesh['layer'])
    for b in m.blocks: fully_shard(b, mesh=mesh['data'])
    D['partners'] = {k: every(mesh[k].mesh.tolist()) for k in ('layer', 'data')}
    fully_shard(m, mesh=mesh['data']); D['at rest'] = {k: [list(here(getattr(m.blocks[0].mlp, k).weight).shape), [str(p) for p in getattr(m.blocks[0].mlp, k).weight.placements]] for k in ('fc', 'proj')}; seen = []
    m.blocks[0].mlp.proj.register_forward_hook(lambda q, *_: seen.append(list(here(q.weight).shape))); k = mesh['data'].get_local_rank(); a, b = get_batch(cfg, 0); m(a.chunk(2)[k], b.chunk(2)[k]); D['borrowed'] = every(seen)
    n = make_model(cfg); [fully_shard(b, mesh=mesh['data']) for b in n.blocks]; fully_shard(n, mesh=mesh['data']); D['FSDP2 first'] = tried(lambda: cut(n, mesh['layer']))
if r == 0: print(json.dumps(D))
dist.destroy_process_group()
