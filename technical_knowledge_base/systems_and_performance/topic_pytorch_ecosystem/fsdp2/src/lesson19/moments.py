"""Every tensor that is in memory during the fourth step on rank 0, asked after each operation and put into kinds. FSDP2's own objects are read (private names of 2.16.0).
usage: moments.py blocks|root|ddp WIDTH LAYERS WINDOWS [foreach|fused|bf16]      Prints one line of JSON: the highest moment of forward, backward and update, and for each block the moment of its way back with most borrowed."""
from tools import *
from collections import defaultdict
from torch.distributed.fsdp import MixedPrecisionPolicy
from torch.nn.parallel import DistributedDataParallel as DDP
from torch.utils._python_dispatch import TorchDispatchMode
from torch.utils._pytree import tree_leaves
how, W, L, B = sys.argv[1], *map(int, sys.argv[2:5]); adam = (sys.argv[5:] or [''])[0]; cfg = GPTConfig(d_model=W, n_layer=L, batch_size=B); m = make_model(cfg); name = {id(b): f'block {i}' for i, b in enumerate(m.blocks)}; name[id(m)] = 'outer part'; size = sum(p.nbytes for p in m.blocks[0].parameters())
low = {'mp_policy': MixedPrecisionPolicy(param_dtype=torch.bfloat16)} if adam == 'bf16' else {}
net = DDP(m) if how == 'ddp' else split(m, **low) if how == 'blocks' else fully_shard(m, mesh=mesh); o = make_optimizer(m); phase = ['forward']
if adam in ('foreach', 'fused'): [g.update(foreach=True if adam == 'foreach' else None, fused=True if adam == 'fused' else None) for g in o.param_groups]
def step(s): phase[0] = 'forward'; l = net(*get_batch(cfg, s * w + r))[1]; phase[0] = 'backward'; l.backward(); phase[0] = 'update'; o.step(); o.zero_grad(); phase[0] = 'after'
for s in range(3): step(s)
own = lambda t: t.to_local() if isinstance(t, DTensor) else t
key = lambda t: own(t).untyped_storage()._cdata
alive = {}
def add(t, kind):
    s = own(t).untyped_storage()
    if s._cdata in alive and torch.UntypedStorage._new_with_weak_ptr(alive[s._cdata][0]) is not None: return
    alive[s._cdata] = (s._weak_ref(), kind)
for p in m.parameters():
    add(p.data, 'own parameters')
    for v in o.state[p].values(): add(v, "own AdamW's memory")
groups = [(name[id(q)], g) for q in m.modules() if how != 'ddp' and hasattr(q, '_get_fsdp_state') for g in q._get_fsdp_state()._fsdp_param_groups]
def now():
    kind = {}
    for n, g in groups:
        for p in g.fsdp_params:
            u = getattr(p, '_unsharded_param', None)
            if u is not None:
                kind[key(u)] = 'whole ' + n
                if u.grad is not None: kind[key(u.grad)] = 'slopes ' + n
            if p.sharded_param.grad is not None: kind[key(p.sharded_param.grad)] = 'own slopes'
        if g._all_gather_result is not None: kind[key(g._all_gather_result.all_gather_output)] = 'arriving ' + n
    if groups:
        c = groups[0][1].comm_ctx
        if c.all_gather_state is not None: kind[key(c.all_gather_state[0].all_gather_output)] = 'message, used'
        for q in c.reduce_scatter_states:
            if isinstance(q[0], torch.Tensor): kind[key(q[0])] = 'leaving'
    else: kind = {key(p.grad): 'own slopes' for p in m.parameters() if p.grad is not None}
    c = defaultdict(int)
    for k, (ref, first) in list(alive.items()):
        s = torch.UntypedStorage._new_with_weak_ptr(ref)
        if s is None: del alive[k]
        else: c[kind.get(k, first)] += s.nbytes()
    return dict(c)
log = []
class Look(TorchDispatchMode):
    def __torch_dispatch__(self, f, t, a=(), k=None):
        out = f(*a, **(k or {})); [add(x, 'kept for backward and at work') for x in tree_leaves(out) if isinstance(x, torch.Tensor)]; log.append((phase[0], now())); return out
with Look(): step(3)
total = lambda d: sum(d.values())
borrowed = lambda d: sum(v for k, v in d.items() if k.split()[0] in ('whole', 'slopes', 'arriving', 'leaving', 'message,'))
show = lambda d: {'all': total(d), 'borrowed': borrowed(d), 'kinds': {k: v for k, v in d.items() if v > 5000}}
D = {'how': how, 'ranks': w, 'width': W, 'layers': L, 'windows': B, 'adam': adam or 'plain', 'highest': {p: show(max((d for q, d in log if q == p), key=total)) for p in ('forward', 'backward', 'update')}}
if how == 'blocks' and adam != 'bf16': D['way back, most borrowed'] = {f'block {i}': show(max((d for q, d in log if q == 'backward' and d.get(f'whole block {i}', 0) >= .99 * size and d.get(f'slopes block {i}', 0) >= .99 * size), key=borrowed)) for i in range(L)}
done(D)
