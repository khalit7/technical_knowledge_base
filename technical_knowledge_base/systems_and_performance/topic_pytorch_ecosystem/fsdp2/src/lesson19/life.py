"""When is each message of FSDP2 made and let go? usage: life.py cpu|cuda gloo|fake WORLD [bf16]. Polls weak references to storages after every operation; one block's calculation is marked by hooks. 'fake' = rank 0 of WORLD, nothing is sent, all memory is allocated as usual."""
import os, sys, weakref, torch, torch.distributed as dist
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../src/model'))); sys.dont_write_bytecode = True
from torch.utils._python_dispatch import TorchDispatchMode
import torch.distributed.fsdp._fully_shard._fsdp_collectives as C
from torch.distributed.fsdp import fully_shard, MixedPrecisionPolicy
from torch.distributed.device_mesh import init_device_mesh
from model import *
dev, back, W = sys.argv[1], sys.argv[2], int(sys.argv[3]); torch.set_num_threads(1)
if back == 'fake':
    from torch.testing._internal.distributed.fake_pg import FakeStore
    dist.init_process_group('fake', rank=0, world_size=W, store=FakeStore())
else: dist.init_process_group('gloo')
r = dist.get_rank(); mesh = init_device_mesh(dev, (W,)); cfg = GPTConfig(); m = make_model(cfg)
k = {'mp_policy': MixedPrecisionPolicy(param_dtype=torch.bfloat16)} if 'bf16' in sys.argv else {}
for b in m.blocks: fully_shard(b, mesh=mesh, **k)
fully_shard(m, mesh=mesh, **k); o = make_optimizer(m)
live, ev, now, on = {}, [], ['rest'], [False]; n = [0]
def wrap(cls, kind):
    old = cls.allocate
    def new(self, size, *, dtype, device):
        t = old(self, size, dtype=dtype, device=device)
        if on[0] and (kind == 'gather' or size[0] * t.element_size() in BIG):
            n[0] += 1; s = t.untyped_storage(); live[n[0]] = s._weak_ref(); ev.append((now[0], '+', kind, n[0], s.nbytes()))
        return t
    cls.allocate = new
B = sum(p.to_local().nbytes for p in m.blocks[0].parameters()) * W; BIG = {B, B // 2, 28160 * W, 14080 * W, 56320 * W, 112640}
wrap(C.DefaultAllGather, 'gather'); wrap(C.DefaultReduceScatter, 'slopes')
def poll():
    for i, w in list(live.items()):
        s = torch.UntypedStorage._new_with_weak_ptr(w)
        if s is None: del live[i]; ev.append((now[0], '-', '', i, 0))
def mark(x):
    poll(); now[0] = x
    if on[0]: ev.append((x, 'MARK', sorted(live), 0, torch.cuda.memory_allocated() if dev == 'cuda' else 0))
class P(TorchDispatchMode):
    def __torch_dispatch__(self, f, t, a=(), kw=None): out = f(*a, **(kw or {})); poll(); return out
for i, b in enumerate(m.blocks):
    b.attn.register_forward_pre_hook(lambda *_, i=i: mark(f'forward, block {i} calculates'))
    b.mlp.register_forward_hook(lambda *_, i=i: mark(f'forward, block {i} has calculated'))
    b.mlp.register_full_backward_pre_hook(lambda *_, i=i: mark(f'backward, block {i} calculates'))
    b.ln1.register_full_backward_hook(lambda *_, i=i: mark(f'backward, block {i} nearly done'))
def step(s): x, y = get_batch(cfg, s * W + r); l = m(x.to(dev), y.to(dev))[1]; mark('forward over'); l.backward(); mark('backward over'); o.step(); o.zero_grad()
for s in range(2): step(s)
on[0] = True; now[0] = 'before'
with P(): step(2)
if r == 0:
    name = {}; print(sys.argv[1:], 'torch', torch.__version__)
    for a, s, kd, i, b in ev:
        if s == '+': name[i] = f'{kd}#{i} {b/1e6:.2f}'; print(f'   {"":38} + {name[i]}')
        elif s == '-': print(f'   {"":38} - {name[i]}')
        else: print(f'{a:38} messages there: {", ".join(name[j] for j in kd) or "none"}' + (f'   allocated {b/1e6:.1f}' if b else ''))
dist.destroy_process_group()
