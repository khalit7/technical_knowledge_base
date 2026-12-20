"""Can the app's own variation in work explain its even-arrival tail at 90%? (section 4's aside; calculated)
Service per read: 4.39 ms on average, shaped like the run's one-at-a-time check (app time p50 4.0, p99 6.6 to 6.8,
max about 9 ms): 97% of reads at the base time, 2% longer by 0.5 to 2.8 ms, 1% longer by 2.8 to 5.2 ms.
Even gaps of 1000 / 204.9 ms (90% of capacity). Lindley's recursion: w[i] = max(0, w[i-1] + s[i-1] - gap).
Latency = wait + service + 0.45 ms offset + 0.48 ms mean send lag (even arrivals at 90%, knee.json).
Run: python src/code/even_lindley.py (needs numpy). Result 2026-12-20: p50 5.25, p90 6.16, p99 9.46 ms."""
import numpy as np

rng = np.random.default_rng(3)
n = 2_000_000
gap = 1000 / 204.9
u = rng.random(n)
extra = np.where(u < 0.97, 0.0, np.where(u < 0.99, rng.uniform(0.5, 2.8, n), rng.uniform(2.8, 5.2, n)))
s = 4.3923 - extra.mean() + extra
w = np.zeros(n)
for i in range(1, n):
    v = w[i - 1] + s[i - 1] - gap
    w[i] = v if v > 0 else 0.0
T = w + s + 0.45 + 0.48
print("p50 p90 p99", np.round(np.percentile(T, [50, 90, 99]), 2))
