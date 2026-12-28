# The first calls of one PyTorch process, each timed with the stopwatch and synchronize(); and x * x timed wrongly and rightly.
import statistics, time, torch
x = torch.rand(512, 256, device="cuda"); layer = torch.rand(256, 1024, device="cuda"); torch.cuda.synchronize()
def once(f):
    torch.cuda.synchronize(); t = time.perf_counter(); f(); torch.cuda.synchronize(); return (time.perf_counter() - t) * 1e6
for name, f in (("torch.softmax(x, -1)", lambda: torch.softmax(x, -1)), ("x @ layer", lambda: x @ layer), ("torch.compile", torch.compile(lambda: torch.softmax(x * 0.125, -1)))):
    t = [once(f) for _ in range(200)]; print(f"{name} | first {t[0]:.0f} | second {t[1]:.0f} | third {t[2]:.0f} | middle of the last 100 {statistics.median(t[100:]):.0f}")
x = torch.rand(268435456, device="cuda"); start, end = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
def wrong():
    torch.cuda.synchronize(); t = time.perf_counter(); y = x * x; return (time.perf_counter() - t) * 1e6
def events():
    start.record(); y = x * x; end.record(); end.synchronize(); return start.elapsed_time(end) * 1e3
for name, f in (("stopwatch around x * x", wrong), ("stopwatch and synchronize", lambda: once(lambda: x * x)), ("two events", events)):
    for _ in range(100): f()
    print(f"{name} | {statistics.median(f() for _ in range(21)):.1f}")
