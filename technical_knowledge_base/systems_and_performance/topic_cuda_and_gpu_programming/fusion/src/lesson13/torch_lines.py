"""The same three lines in PyTorch: line by line, compiled, and our joined kernel called from Python; one method for all: two events, the middle of 21 after 100 (at least 5) warm launches."""
import ctypes, math, sys, torch
from torch.profiler import profile, ProfilerActivity
lib = ctypes.CDLL(sys.argv[1]); d = torch.device('cuda')
hidden = torch.ones(64, 64, dtype=torch.bool, device=d).triu(1)
def lines(x): return torch.softmax((x * 0.125).masked_fill(hidden, -math.inf), -1)
joined = torch.compile(lines)
def middle(go, warm=100):
    for _ in range(warm): go()
    t = []
    for _ in range(21):
        a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True); a.record(); go(); b.record(); b.synchronize(); t.append(a.elapsed_time(b) * 1000)
    return sorted(t)[10]
for rows in (2048, 2097152):
    n = rows * 64; x = ((torch.arange(n, device=d) * 7 % 23) - 11).float().view(-1, 64, 64); y = torch.empty_like(x)
    def ours(): lib.run_joined(ctypes.c_void_p(x.data_ptr()), ctypes.c_void_p(y.data_ptr()), rows)
    p, q = lines(x), joined(x); ours(); torch.cuda.synchronize(); print(f'{rows} rows | largest difference from line by line: compiled {(q - p).abs().max():.1e}, ours {(y - p).abs().max():.1e}')
    a = [middle(lambda: lines(x)), middle(lambda: joined(x)), middle(ours)]; print(f'{rows} rows | line by line {a[0]:.2f} | compiled {a[1]:.2f} | our kernel {a[2]:.2f}')
    z = x * 0.125; m = z.masked_fill(hidden, -math.inf)
    print(f'{rows} rows | x * 0.125 {middle(lambda: x * 0.125):.2f} | masked_fill {middle(lambda: z.masked_fill(hidden, -math.inf)):.2f} | softmax {middle(lambda: torch.softmax(m, -1)):.2f}')
    for name, go in (('line by line', lines), ('compiled', joined)):
        with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as prof: go(x); torch.cuda.synchronize()
        print(f'{rows} rows | kernels, {name}:', ' ; '.join(e.name for e in sorted(prof.events(), key=lambda e: e.time_range.start) if e.device_type.name == 'CUDA' if 'Sync' not in e.name and 'aten::' not in e.name))
