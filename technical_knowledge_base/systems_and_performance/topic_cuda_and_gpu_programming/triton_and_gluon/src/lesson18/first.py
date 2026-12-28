"""The first launch compiles: three launches of the page's square after each other, in a new process. usage: python first.py <empty cache folder>, twice."""
import os, sys, time
os.environ['TRITON_CACHE_DIR'] = sys.argv[1]
import torch
from kernels18 import square
x = torch.rand(1000, device='cuda'); y = torch.empty_like(x); torch.cuda.synchronize(); T = []
for _ in range(3): t = time.perf_counter(); square[(4,)](x, y, 1000, TILE=256); torch.cuda.synchronize(); T.append((time.perf_counter() - t) * 1e3)
print('three launches, ms:', ' '.join(f'{t:.2f}' for t in T))
