# one layer of the small GPT, compiled: what is launched?
import math
import torch
from torch import nn
from torch.nn import functional as F
from torch.profiler import ProfilerActivity, profile
from queue_time import time_us

class Layer(nn.Module):
    def __init__(self):
        super().__init__()
        self.norm1, self.norm2 = nn.LayerNorm(256), nn.LayerNorm(256)
        self.qkv, self.proj = nn.Linear(256, 768), nn.Linear(256, 256)
        self.up, self.down = nn.Linear(256, 1024), nn.Linear(1024, 256)
        self.register_buffer("later", torch.ones(64, 64, dtype=torch.bool).triu(1))

    def attention(self, x):
        q, k, v = [t.view(8, 64, 4, 64).transpose(1, 2) for t in self.qkv(x).split(256, dim=2)]
        fit = (q @ k.transpose(2, 3)) * 0.125
        mixed = fit.masked_fill(self.later, -math.inf).softmax(-1) @ v
        return self.proj(mixed.transpose(1, 2).reshape(8, 64, 256))

    def forward(self, x):
        x = x + self.attention(self.norm1(x))
        return x + self.down(F.gelu(self.up(self.norm2(x))))

torch.manual_seed(0)
layer = Layer().cuda()
x = torch.randn(8, 64, 256, device="cuda")
fast = torch.compile(layer)
with torch.no_grad():
    difference = (fast(x) - layer(x)).abs().max().item()
    fast(x)
    for name, run in (("line by line", layer), ("compiled", fast)):
        with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as seen:
            run(x)
            torch.cuda.synchronize()
        launched = [e for e in seen.events() if "CUDA" in str(e.device_type).upper()]
        launched.sort(key=lambda e: e.time_range.start)
        print(f"{name}: {len(launched)} launches")
        for e in launched:
            print("  ", e.name)
    print(f"line by line {time_us(lambda: layer(x), 10):.0f} us, compiled {time_us(lambda: fast(x), 10):.0f} us")
print(f"largest difference between the two: {difference:.1e}")
