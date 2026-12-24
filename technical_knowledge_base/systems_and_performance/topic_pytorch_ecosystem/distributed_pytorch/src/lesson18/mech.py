"""Measured for sections 3, 5, 6 and 7: what the wrapper does in one step. Four layers without bias, a bucket for each; two ranks, gloo. Prints JSON on rank 0."""
import contextlib, json, time
import torch, torch.distributed as dist, torch.nn as nn
import torch._C._distributed_c10d as c10d
from torch.nn.parallel import DistributedDataParallel as DDP
from alice import TableModel, batch, loss_of
torch.set_num_threads(1); dist.init_process_group('gloo'); rank = dist.get_rank(); null = contextlib.nullcontext; out = {}
def seen(): return [e['profiling_name'].split(':')[-1] for e in json.loads(c10d._dump_fr_trace_json(True, False)).get('entries', [])]
def calls(fn): a = len(seen()); fn(); time.sleep(.05); return [c for c in seen()[a:] if c != 'barrier']
def same(t): c = [torch.zeros_like(t) for _ in range(2)]; dist.all_gather(c, t.detach().contiguous()); return torch.equal(*c)
class Net(nn.Module):
    def __init__(self, bn): super().__init__(); self.l = nn.ModuleList(nn.Linear(300, 300, bias=False) for _ in range(4)); self.bn = nn.BatchNorm1d(300) if bn else None
    def forward(self, x, skip=None):
        for i, l in enumerate(self.l): x = x if i == skip else l(x)
        return self.bn(x) if self.bn else x
def new(bn=False): torch.manual_seed(0); m = Net(bn); return m, DDP(m, bucket_cap_mb=.3)
torch.manual_seed(rank + 5); x = torch.randn(4, 300); m, d = new()
for _ in range(2): d(x).square().sum().backward(); m.zero_grad()
ready, t0 = [], 0.
for l in m.l: l.weight.register_post_accumulate_grad_hook(lambda p: ready.append(round(time.time() - t0, 2)))
def go(skip=None, late=0.):
    global t0
    o = d(x, skip).square().sum(); dist.barrier(); time.sleep(late * rank); ready.clear(); t0 = time.time(); o.backward(); went.append(round(time.time() - t0, 2))
went = []; c = calls(lambda: go(late=1.)); out['rank 1 is a second late'] = {'calls': c, 'rank 0 has its slopes after, s': list(ready), 'backward returns after, s': went[-1]}; m.zero_grad()
c = calls(lambda: go(skip=1, late=1.)); g = [None if l.weight.grad is None else same(l.weight.grad) for l in m.l]; out['layer 1 left out on both ranks'] = {'calls': c, 'backward returns after, s': went[-1], 'slopes are the mean': g}
torch.optim.SGD(m.parameters(), lr=.01).step(); out['copies equal after the update with a layer left out'] = [same(l.weight) for l in m.l]
m, d = new(); [d(x).sum().backward() for _ in range(2)]
def piece(f, b):
    with d.no_sync() if f else null(): o = d(x).sum()
    with d.no_sync() if b else null(): o.backward()
for f in (0, 1):
    for b in (0, 1): m.zero_grad(); out[f'no_sync: forward {"in" if f else "out"}side, backward {"in" if b else "out"}side'] = len(calls(lambda: piece(f, b)))
m, d = new(True); [d(x).sum().backward() for _ in range(2)]; out['BatchNorm, pieces inside no_sync'] = [calls(lambda: piece(1, 1)) for _ in range(2)]
# BatchNorm: is the mean over the ranks still the slope of the whole batch?
def bn(net, q): torch.manual_seed(0); return (net(q) * torch.arange(1., 1 + len(q[0]))).square().mean()
torch.manual_seed(1); whole = torch.randn(8, 6); torch.manual_seed(2); a = nn.Sequential(nn.Linear(6, 6), nn.BatchNorm1d(6), nn.ReLU(), nn.Linear(6, 6)); bn(a, whole).backward(); one = a[0].weight.grad.clone(); a.zero_grad()
bn(a, whole[4 * rank:4 * rank + 4]).backward(); g = a[0].weight.grad; dist.all_reduce(g); g /= 2; out['BatchNorm, mean of the slopes against the whole batch'] = {'largest gap': (g - one).abs().max().item(), 'largest slope': one.abs().max().item()}
# the sum instead of the mean, table model, 300 steps: how far have the numbers moved?
def far(opt, k):
    t = TableModel(); start = t.table.detach().clone(); o = opt(t.parameters()); gen = torch.Generator().manual_seed(0)
    for _ in range(300): (k * loss_of(t, *batch(gen))).backward(); o.step(); o.zero_grad()
    return (t.table.detach() - start).norm().item()
adamw, sgd = lambda p: torch.optim.AdamW(p, lr=.03, weight_decay=0.), lambda p: torch.optim.SGD(p, lr=.03)
out['slopes twice as large, distance moved'] = {'AdamW': far(adamw, 2) / far(adamw, 1), 'plain': far(sgd, 2) / far(sgd, 1)}
# the end of a script: rank 1 leaves while rank 0 still works
dist.barrier(); every = [None, None]; dist.all_gather_object(every, out)
if rank == 0: time.sleep(2)
t = time.time(); dist.destroy_process_group(); s = time.time() - t
if rank == 0: print(json.dumps(every))
else: import sys; print(f'destroy on rank 1 took {s:.2f} s while rank 0 worked for 2', file=sys.stderr)
