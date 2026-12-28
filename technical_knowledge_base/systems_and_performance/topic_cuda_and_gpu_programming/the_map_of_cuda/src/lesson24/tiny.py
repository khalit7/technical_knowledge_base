# 4 million products of 4 x 4: PyTorch's @, and the same as one line, without and with torch.compile
import torch

n = 4_000_000
a = torch.randn(n, 4, 4, device="cuda")
b = torch.randn(n, 4, 4, device="cuda")

def at(a, b):
    return a @ b

def one_line(a, b):
    return (a.unsqueeze(3) * b.unsqueeze(1)).sum(2)

for name, way in (("at", at), ("one_line", one_line), ("compiled", torch.compile(one_line))):
    start, end = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
    times = []
    for launch in range(41):
        torch.cuda.synchronize()
        start.record()
        c = way(a, b)
        end.record()
        torch.cuda.synchronize()
        times.append(start.elapsed_time(end) * 1000)
    print(f"{name}: {sorted(times[20:])[10]:.0f} us, largest difference {(c - a @ b).abs().max().item():.6f}", flush=True)
