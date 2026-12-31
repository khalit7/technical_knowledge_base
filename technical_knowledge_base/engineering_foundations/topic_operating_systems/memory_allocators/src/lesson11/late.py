"""tracemalloc started late, beside 100 MB of live records: what it counts, and whether it still finds the line that grows."""
import os, tracemalloc
old = [os.urandom(1000) for i in range(100_000)]
tracemalloc.start()
print(f'started late: {tracemalloc.get_traced_memory()[0] / 1e6:.1f} MB counted, 100 MB alive')
before = tracemalloc.take_snapshot()
for i in range(15_000):
    old.append(os.urandom(1000))
print(tracemalloc.take_snapshot().compare_to(before, 'lineno')[0])
