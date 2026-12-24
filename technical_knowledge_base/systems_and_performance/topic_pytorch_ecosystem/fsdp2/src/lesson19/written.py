"""Bytes that rank 0 hands to its sockets in one step, DDP and FSDP2 (/proc/self/io), beside three single calls with 8 MB as a check. Prints one line of JSON."""
from tools import *
from torch.nn.parallel import DistributedDataParallel as DDP
io = lambda: int(next(l for l in open('/proc/self/io') if l.startswith('wchar')).split()[1])
def wrote(fn): dist.barrier(); a = io(); fn(); return io() - a
n = 2_000_000; D = {'ranks': w, 'one call, 8 MB': {'all-gather': wrote(lambda: dist.all_gather_into_tensor(torch.empty(w * n), torch.ones(n))), 'all-reduce': wrote(lambda: dist.all_reduce(torch.ones(n))), 'reduce-scatter': wrote(lambda: dist.reduce_scatter_tensor(torch.empty(n // w), torch.ones(n)))}}
for how in ('ddp', 'fsdp'):
    m = make_model(cfg); net = DDP(m) if how == 'ddp' else split(m); o = make_optimizer(m)
    def step(s): x, y = get_batch(cfg, s); net(x.chunk(w)[r], y.chunk(w)[r])[1].backward(); o.step(); o.zero_grad()
    for s in range(3): step(s)
    D[how] = wrote(lambda: step(3)); D[how + ', calls'] = [(k, b) for k, b, _ in calls(lambda: step(4))[1] if b > 5000]
done(D)
