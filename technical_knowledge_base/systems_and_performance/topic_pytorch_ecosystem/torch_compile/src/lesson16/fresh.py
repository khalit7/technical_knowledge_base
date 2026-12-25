"""Called by on_cpu.py: line() eager on 1,000,000 numbers, 40 calls: median ms and median number of pages of fresh memory per call. One JSON line."""
import json, resource, statistics as S, time, torch
from line import line
torch.set_num_threads(4); x = torch.randn(1_000_000); T, F = [], []; q = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_minflt
for _ in range(40): p = q(); a = time.perf_counter(); line(x); T.append(1e3 * (time.perf_counter() - a)); F.append(q() - p)
print(json.dumps({'ms': S.median(T), 'pages': S.median(F)}))
