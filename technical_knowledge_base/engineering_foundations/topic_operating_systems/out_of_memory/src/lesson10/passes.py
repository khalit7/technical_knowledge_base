import resource, sys, time
import numpy as np

size = int(sys.argv[1]) * 1_000_000              # in MB
data = np.zeros(size, dtype=np.uint8)
for number in range(1, int(sys.argv[2]) + 1):
    start = time.time()
    before = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    data[::4096] += 1                            # one byte in every page
    after = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    print(f'pass {number}: {(time.time() - start) * 1000:6,.0f} ms, '
          f'{after - before:7,} major faults', flush=True)
