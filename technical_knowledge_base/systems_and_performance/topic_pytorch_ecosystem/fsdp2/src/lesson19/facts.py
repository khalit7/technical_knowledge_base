"""Counts and comparisons that the lesson quotes, on 2 ranks (python -m torch.distributed.run ... facts.py). Prints one line of JSON."""
from tools import *
from torch.nn.parallel import DistributedDataParallel as DDP
from torch.distributed.fsdp import MixedPrecisionPolicy
from torch.distributed.checkpoint.state_dict import StateDictOptions, get_model_state_dict
D = {'torch': torch.__version__}
# held, and the optimiser's two numbers
f = split(make_model(cfg)); o = make_optimizer(f); f(*share(0))[1].backward(); o.step()
D['own bytes, by rank'] = everybody(sum(p.to_local().nbytes for p in f.parameters())); D['optimiser, by rank'] = everybody(sum(v.to_local().nbytes for s in o.state.values() for k, v in s.items() if k != 'step'))
D['rows'] = everybody({n: list(p.to_local().shape) for n, p in list(f.named_parameters())[:2] + [('fc', f.blocks[0].mlp.fc.weight)]})
# the slopes of one backward pass: one process with 8 windows, DDP and FSDP2 with a share each
one = make_model(cfg); one(*get_batch(cfg, 0))[1].backward(); f = split(make_model(cfg)); d = make_model(cfg); net = DDP(d)
_, D['fsdp, one pass'] = calls(lambda: f(*share(0))[1].backward()); net(*share(0))[1].backward(); gd = [p.grad.clone() for p in d.parameters()]; _, c = calls(lambda: net(*share(0))[1].backward()); D['ddp, second pass'] = count(c)
gf = [whole(p.grad) for p in f.parameters()]; far = lambda a, b: max((x - y).abs().max().item() for x, y in zip(a, b)); g1 = [p.grad for p in one.parameters()]
D['largest difference of a slope'] = {'fsdp, one process': far(gf, g1), 'ddp, one process': far(gd, g1), 'fsdp, ddp': far(gf, gd), 'largest slope': max(g.abs().max().item() for g in g1)}
n, c = calls(lambda: torch.nn.utils.clip_grad_norm_(f.parameters(), 1.)); D['clip'] = count(c)
# the optimiser made too early
m = make_model(cfg); old = list(m.parameters()); split(m); m(*share(0))[1].backward(); D['too early'] = {'old tensors with a slope': sum(p.grad is not None for p in old), 'of': len(old), 'new ones with a slope': sum(p.grad is not None for p in m.parameters()), 'old and new the same object': sum(a is b for a, b in zip(old, m.parameters()))}
# a forward pass without a backward pass
f = split(make_model(cfg))
with torch.no_grad(): f(*share(0))
D['whole after an evaluation'] = [n for n, p in f.named_parameters() if not isinstance(p, DTensor)]; f.reshard(); D['whole after reshard'] = [n for n, p in f.named_parameters() if not isinstance(p, DTensor)]
try: f.tok(share(0)[0])
except Exception as e: D['f.tok(x) directly'] = f'{type(e).__name__}: {e}'
# 16-bit
D['policy'] = {}
for name, k in (('none', {}), ('param_dtype', dict(param_dtype=torch.bfloat16)), ('param_dtype and reduce_dtype', dict(param_dtype=torch.bfloat16, reduce_dtype=torch.bfloat16))):
    f = split(make_model(cfg), mp_policy=MixedPrecisionPolicy(**k)); (s, l), c1 = calls(lambda: f(*share(0))); _, c2 = calls(l.backward); D['policy'][name] = {'calls': count(c1 + c2), 'brought in': sum(b for _, b, _ in c1 + c2), 'scores': str(s.dtype), 'loss inside': mean(l), 'stored': str(f.tok.weight.to_local().dtype)}
with torch.autocast('cpu', dtype=torch.bfloat16): f = split(make_model(cfg)); (s, l), c = calls(lambda: f(*share(0)))
D['autocast'] = {'calls, forward': count(c), 'scores': str(s.dtype)}
# keep the blocks whole after forward; a batch in four pieces
_, c = calls(lambda: split(make_model(cfg), reshard_after_forward=False)(*share(0))[1].backward()); D['reshard_after_forward=False'] = count(c)
f = split(make_model(cfg)); f(*share(0))[1].backward(); f.zero_grad(); D['four pieces'] = {}; G = []
for sync in (True, False):
    def pieces():
        for i in range(4):
            if not sync: f.set_requires_gradient_sync(i == 3)
            (f(*share(i))[1] / 4).backward()
    _, c = calls(pieces); D['four pieces']['exchange every time' if sync else 'only the last'] = dict(Counter(k for k, _, _ in c)); G.append([whole(p.grad).clone() for p in f.parameters()]); f.zero_grad()
D['four pieces']['largest difference'] = far(*G)
# whole tensors on rank 0
_, c = calls(f.state_dict); full, c2 = calls(lambda: get_model_state_dict(f, options=StateDictOptions(full_state_dict=True, cpu_offload=True))); D['state_dict'] = {'calls': len(c), 'calls, full': len(c2), 'names in the full one, by rank': everybody(len(full))}
# evaluation value of code/alone.py
with torch.no_grad(): D['loss of batch 99, one process, new model'] = make_model(cfg)(*get_batch(cfg, 99))[1].item()
done(D)
