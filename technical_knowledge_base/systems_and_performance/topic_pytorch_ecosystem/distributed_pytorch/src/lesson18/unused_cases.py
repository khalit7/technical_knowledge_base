"""Measured for section 7: a layer that gets no slope, on both ranks or on one, with and without find_unused_parameters. One case for each launch: CASE USE FIND, USE in none, rank0."""
import sys, time
from datetime import timedelta
import torch, torch.distributed as dist, torch.nn as nn
from torch.nn.parallel import DistributedDataParallel as DDP
use, find = sys.argv[1], sys.argv[2] == 'find'
dist.init_process_group('gloo', timeout=timedelta(seconds=5)); rank = dist.get_rank()
class Model(nn.Module):
    def __init__(self): super().__init__(); self.first, self.extra = nn.Linear(2, 2), nn.Linear(2, 2)
    def forward(self, x, on): x = self.first(x); return self.extra(x) if on else x
m = DDP(Model(), find_unused_parameters=find); say = lambda t: print(t + '\n', end='', flush=True)
for step in range(2):
    t = time.time()
    try: m(torch.ones(1, 2), use == 'rank0' and rank == 0).sum().backward(); say(f'rank {rank}: step {step} done, grad of extra: {m.module.extra.weight.grad is not None}')
    except Exception as e: say(f'rank {rank}: step {step} after {time.time() - t:.1f} s {type(e).__name__}: {str(e)}'); time.sleep(7 if rank else 0); break
