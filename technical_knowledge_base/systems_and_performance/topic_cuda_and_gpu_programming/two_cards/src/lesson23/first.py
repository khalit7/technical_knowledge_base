"""Three small questions. 1: how long does a group's first call take when card 1 comes 3 seconds late, and the second call? 2: do both cards hold the same bits after an all-reduce of random numbers? 3: a check of the sizes by hand before the loop.
usage: torchrun --standalone --nproc-per-node 2 first.py"""
import os, time
from datetime import timedelta
import torch, torch.distributed as dist
rank = int(os.environ['RANK']); torch.cuda.set_device(rank); dist.init_process_group('nccl', timeout=timedelta(seconds=20)); x = torch.ones(1000, device='cuda'); torch.cuda.synchronize()
for name in ('first', 'second'):
    if rank == 1: time.sleep(3)
    t = time.time(); dist.all_reduce(x); a = time.time() - t; torch.cuda.synchronize()
    if rank == 0: print(f'{name} call, card 1 comes 3 s late: came back after {a:.4f} s, done after {time.time() - t:.1f} s', flush=True)
torch.manual_seed(rank); r = torch.randn(3186944, device='cuda'); dist.all_reduce(r); both = torch.empty(2 * len(r), device='cuda'); dist.all_gather_into_tensor(both, r)
if rank == 0: print('same bits on both cards:', torch.equal(both[:len(r)], both[len(r):]), flush=True)
dist.destroy_process_group()
