"""One training step of the small GPT, event by event on rank 0: which parts are whole, slopes of whole parts, and the messages that lie in memory. It looks into FSDP2's own objects
(private names of 2.16.0) and wraps its two calls. usage: trace.py blocks | root      Prints one line of JSON."""
from tools import *
import weakref
import torch.distributed.fsdp._fully_shard._fsdp_collectives as C
m = make_model(cfg); m = split(m) if sys.argv[1] == 'blocks' else fully_shard(m, mesh=mesh); o = make_optimizer(m); name = {id(m): 'outer', **{id(b): f'block {i}' for i, b in enumerate(m.blocks)}}; log, mail = [], []
def held():
    W, S = {}, {}
    for q in [m, *m.blocks]:
        if not hasattr(q, '_get_fsdp_state'): continue
        for g in q._get_fsdp_state()._fsdp_param_groups:
            for p in g.fsdp_params:
                u = getattr(p, '_unsharded_param', None)
                if u is None: continue
                W[name[id(q)]] = W.get(name[id(q)], 0) + u.untyped_storage().nbytes()
                if u.grad is not None: S[name[id(q)]] = S.get(name[id(q)], 0) + u.grad.untyped_storage().nbytes()
    return {k: v for k, v in W.items() if v}, S
def event(what, **k): W, S = held(); M = [[a, n] for a, q, n in mail if q() is not None]; log.append({'event': what, **k, 'whole': W, 'slopes': S, 'messages': M, 'sum': sum(W.values()) + sum(S.values()) + sum(n for _, n in M)})
def wrap(cls, kind):
    f = cls.__call__
    def g(self, output_tensor, input_tensor, *a, **k):
        big = output_tensor if kind == 'gather' else input_tensor; mail.append((kind, weakref.ref(big), big.untyped_storage().nbytes()))
        out = f(self, output_tensor, input_tensor, *a, **k); event(kind, bytes_in=input_tensor.nbytes, bytes_out=output_tensor.nbytes); return out
    cls.__call__ = g
wrap(C.DefaultAllGather, 'gather'); wrap(C.DefaultReduceScatter, 'reduce')
for i, b in enumerate(m.blocks):
    b.attn.register_forward_pre_hook(lambda *_, i=i: event(f'forward, block {i}')); b.attn.qkv.register_full_backward_hook(lambda *_, i=i: event(f'backward, block {i}, end'))
for s in range(3): log.clear(); l = m(*get_batch(cfg, s * w + r))[1]; event('between'); l.backward(); event('after backward'); o.step(); o.zero_grad()
done({'step': 2, 'ranks': w, 'events': log})
