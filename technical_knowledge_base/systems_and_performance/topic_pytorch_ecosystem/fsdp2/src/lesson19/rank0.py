"""One card. Rank 0 of N with PyTorch's 'fake' process group: every buffer is allocated, nothing is sent (so counts of memory, no times, no right values). usage: rank0.py; output in l19.json, "card""""
import os, sys, gc, runpy, torch, torch.distributed as dist
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../src/model'))); sys.dont_write_bytecode = True
from torch.testing._internal.distributed.fake_pg import FakeStore
from torch.distributed.fsdp import fully_shard, MixedPrecisionPolicy
from torch.distributed.device_mesh import init_device_mesh
from torch.nn.parallel import DistributedDataParallel as DDP
from model import *
Z = [0]; here = os.path.dirname(os.path.abspath(__file__)); D = 'cuda' if torch.cuda.is_available() else 'cpu'
C = torch.cuda; mb = lambda v: round(v / 1e6, 1)
A = C.memory_allocated if D == 'cuda' else lambda: 0
def top():
    if D == 'cpu': return 0, 0
    v = C.max_memory_allocated() - Z[0], C.max_memory_reserved(); C.reset_peak_memory_stats(); return v
def run(how, N, adam={}, low=False, W=512, L=8, B=2, T=64):
    gc.collect(); D == 'cuda' and C.empty_cache(); zero = Z[0] = A()
    dist.init_process_group('nccl' if D == 'cuda' else 'gloo', rank=0, world_size=1, store=dist.HashStore()) if how == 'ddp' else dist.init_process_group('fake', rank=0, world_size=N, store=FakeStore())
    mesh = init_device_mesh(D, (1 if how == 'ddp' else N,)) # = init_device_mesh(D, (N,))
    cfg = GPTConfig(d_model=W, n_layer=L, batch_size=B); m = make_model(cfg)
    k = {'mp_policy': MixedPrecisionPolicy(param_dtype=torch.bfloat16)} if low else {}
    if how == 'ddp': m = m.to(D); net = DDP(m)
    else:
        net = m
        if how == 'blocks': [fully_shard(b, mesh=mesh, **k) for b in m.blocks]
        fully_shard(m, mesh=mesh, **k)
    o = make_optimizer(m); [g.update(adam) for g in o.param_groups]; r = {}
    for s in range(4):
        x, y = get_batch(cfg, s, D); rest = A() - zero; top(); l = net(x, y)[1]; r['kept'] = A() - rest - zero; r['forward'] = top()
        l.backward(); r['back'] = top(); o.step(); r['update'] = top(); o.zero_grad(); del l, x, y
    P = 101.1; print(f"{how} {N} ranks {adam} {'16 bits' if low else ''} {W}/{L}/{B}: moved to {next(m.parameters()).device.type}, between steps {mb(rest)}; forward {mb(r['forward'][0])}, way back {mb(r['back'][0])}, update {mb(r['update'][0])}; after forward {mb(r['kept'])} more; reserved at most {mb(max(v[1] for v in r.values() if isinstance(v, tuple)))}", flush=True)
    del m, net, o; dist.destroy_process_group()
for c in (('blocks', 4), ('blocks', 2), ('root', 4), ('blocks', 2, {'fused': True}), ('blocks', 4, {}, True), ('ddp', 1), ('ddp', 1, {'fused': True})):
    try: run(*c)
    except Exception as e: print(c, 'FAILED', type(e).__name__, str(e)[:300], flush=True); dist.is_initialized() and dist.destroy_process_group()
run('blocks', 4, {}, False, 256, 4, 8); run('root', 4, {}, False, 256, 4, 8)

run('blocks', 4, {'fused': True}, False, 2048, 8, 4); run('blocks', 4, {}, False, 2048, 8, 4)
