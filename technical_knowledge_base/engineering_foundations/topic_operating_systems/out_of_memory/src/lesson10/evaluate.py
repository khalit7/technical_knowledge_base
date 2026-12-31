import sys
import torch
from torch import nn

kind = sys.argv[1]

def resident():   # MB of this process that lie in frames
    for line in open('/proc/self/status'):
        if line.startswith('VmRSS'):
            return int(line.split()[1]) * 1024 / 1e6

model = nn.Sequential(nn.Linear(256, 1024), nn.ReLU(),
                      nn.Linear(1024, 1024), nn.ReLU(), nn.Linear(1024, 1))
total, last = 0, []
for step in range(1, 301):
    rows = torch.randn(256, 256)
    loss = (model(rows) ** 2).mean()
    if kind == 'sum':
        total = total + loss                     # looks harmless
    else:
        total = total + loss.item()              # only the number
    if kind == 'buffer':
        last = (last + [torch.randn(256, 1024)])[-100:]   # the last 100
    if step in (1, 50, 100, 150, 200, 250, 300):
        print(f'step {step:3}: {resident():5.0f} MB', flush=True)
