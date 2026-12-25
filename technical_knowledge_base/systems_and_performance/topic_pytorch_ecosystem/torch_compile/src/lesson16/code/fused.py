import torch
from line import line
from timing import time_ms

device = "cuda" if torch.cuda.is_available() else "cpu"
fast = torch.compile(line)
for n in [4, 1_000_000, 100_000_000]:
    x = torch.randn(n, device=device)
    for name, f in [("as usual", line), ("compiled", fast)]:
        print(f"{n:11,} numbers, {name}: %.3f ms (%.3f to %.3f)" % time_ms(lambda: f(x)))
