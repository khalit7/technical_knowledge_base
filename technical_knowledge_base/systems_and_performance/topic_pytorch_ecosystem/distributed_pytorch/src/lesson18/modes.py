"""Measured for section 7: what TORCH_DISTRIBUTED_DEBUG=DETAIL notices, one case for each launch: modes.py kind | shape | ddp"""
import sys, time
from datetime import timedelta
import torch, torch.distributed as dist, torch.nn as nn
dist.init_process_group('gloo', timeout=timedelta(seconds=5)); rank = dist.get_rank(); case = sys.argv[1]
try:
    if case == 'ddp': nn.parallel.DistributedDataParallel(nn.Linear(2, 2))
    elif case == 'kind' and rank: dist.broadcast(torch.ones(2), src=0)
    else: dist.all_reduce(torch.ones(3 if case == 'shape' and rank else 2))
    print(f'rank {rank}: no error\n', end='', flush=True)
except Exception as e: print(f'rank {rank}: {type(e).__name__}: {str(e)[:300]}\n', end='', flush=True); time.sleep(2)
