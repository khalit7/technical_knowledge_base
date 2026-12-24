"""Measured for section 6: rank 0 alone measures, through the wrapper, a model with a buffer. usage: buffer_eval.py ddp | model"""
import sys, time
from datetime import timedelta
import torch, torch.distributed as dist, torch.nn as nn
from torch.nn.parallel import DistributedDataParallel as DDP
dist.init_process_group('gloo', timeout=timedelta(seconds=5)); rank = dist.get_rank(); say = lambda t: print(t + '\n', end='', flush=True)
torch.manual_seed(0); m = nn.Sequential(nn.Linear(2, 2), nn.BatchNorm1d(2)); d = DDP(m); x = torch.randn(4, 2)
try:
    for step in range(3):
        d.train(); d(x).sum().backward(); m.zero_grad()
        if rank == 0:
            d.eval()
            with torch.no_grad(): (d if sys.argv[1] == 'ddp' else m)(x)
        say(f'rank {rank}: step {step} done')
except Exception as e: say(f'rank {rank}: {type(e).__name__}: {str(e)[:200]}'); time.sleep(6)
