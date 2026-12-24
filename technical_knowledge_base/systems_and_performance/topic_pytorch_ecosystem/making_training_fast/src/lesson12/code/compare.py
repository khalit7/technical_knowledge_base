import importlib
import statistics
import sys
import time
from timing import wait

versions = {}
for name in sys.argv[1:]:       # two files, without the .py
    job = importlib.import_module(name)
    versions[name] = (job.step, job.endless(), [])

for i in range(6):              # six rounds, the first does not count
    for step, batches, times in versions.values():
        wait()
        start = time.perf_counter()
        for _ in range(20):
            step(batches)
        wait()
        if i > 0:
            times.append(1000 * (time.perf_counter() - start) / 20)

for name, (_, _, times) in versions.items():
    print(f"{name:5}{statistics.median(times):6.2f} ms, "
          f"from {min(times):.2f} to {max(times):.2f}")
