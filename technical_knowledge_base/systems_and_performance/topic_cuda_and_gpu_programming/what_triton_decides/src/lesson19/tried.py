"""What torch.compile measured when it chose for energy: two batches, the second one gives the kernel for any number of rows. usage: tried.py <rows> <rows>, with TORCH_LOGS as in tried.sh (only for measuring)."""
import sys
import torch
def energy(x): return (x * x).sum(-1)
fast = torch.compile(energy)
for rows in map(int, sys.argv[1:]): print('rows', rows, flush=True); fast(torch.randn(rows, 64, device='cuda'))
