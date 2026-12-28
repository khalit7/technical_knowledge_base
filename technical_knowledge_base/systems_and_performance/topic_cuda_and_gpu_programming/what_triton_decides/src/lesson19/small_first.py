# the search runs at the size of the first calls, the work comes later
import sys
import torch
from queue_time import time_us

def energy(x):                                # one number for each row
    return (x * x).sum(-1)

torch.manual_seed(0)
large = torch.randn(2097152, 64, device="cuda")
fast = torch.compile(energy)
for rows in [int(a) for a in sys.argv[1:]]:   # the batches that come first
    fast(torch.randn(rows, 64, device="cuda"))
right = (energy(large) - fast(large)).abs().max().item() < 1e-4
print(f"first batches {sys.argv[1:]}: right {right}, {time_us(lambda: fast(large)):.0f} us")
