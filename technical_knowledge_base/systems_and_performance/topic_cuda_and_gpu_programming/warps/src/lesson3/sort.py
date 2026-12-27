"""Lesson 3, section 6: what it costs to put the numbers in order first. 67,108,864 float32, plus and minus mixed, on the card; stopwatch around the call and torch.cuda.synchronize(), median of 21 after 5 to warm up."""
import statistics, time, torch
n = 1 << 26; x = torch.full((n,), 0.5, device="cuda"); x[1::2] = -0.5; r = torch.rand(n, device="cuda") * 2 - 1
def us(f):
    t = []
    for k in range(26):
        torch.cuda.synchronize(); a = time.perf_counter(); f(); torch.cuda.synchronize(); t.append((time.perf_counter() - a) * 1e6)
    return statistics.median(t[5:])
for name, v in (("plus and minus 0.5", x), ("numbers by chance", r)):
    print(f"sort, {name} | {us(lambda: torch.sort(v)):.0f}")
    print(f"put the positive ones first, {name} | {us(lambda: torch.cat([v[v > 0], v[v <= 0]])):.0f}")
s = torch.sort(x, descending=True).values; assert bool((s[: n // 2] == .5).all()) and bool((s[n // 2 :] == -.5).all())
print("torch", torch.__version__)
