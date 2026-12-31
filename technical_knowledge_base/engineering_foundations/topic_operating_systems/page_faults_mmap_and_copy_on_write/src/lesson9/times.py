import statistics, time
import numpy as np
first, again = [], []
for _ in range(21):
    a = np.zeros(40_960_000, dtype=np.uint8); v = a[::4096]
    t = time.perf_counter(); v[:] = 1; u = time.perf_counter(); v[:] = 2; w = time.perf_counter()
    first.append(1e9 * (u - t) / 10000); again.append(1e9 * (w - u) / 10000); del a, v
print(f'per page, median of 21: first write {statistics.median(first):.0f} ns (from {min(first):.0f} to {max(first):.0f}), second write {statistics.median(again):.1f} ns')
