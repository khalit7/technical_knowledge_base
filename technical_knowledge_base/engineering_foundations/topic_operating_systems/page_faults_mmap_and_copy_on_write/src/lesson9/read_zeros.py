import resource
import numpy as np
faults = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_minflt
own = lambda: int(open('/proc/self/statm').read().split()[1]) * 4096
a = np.zeros(40_960_000, dtype=np.uint8); a[0] = 1
for what, job in (('read one byte of each page', lambda: int(a[::4096].sum())), ('then write one byte of each', lambda: a.__setitem__(slice(None, None, 4096), 1))):
    f, m = faults(), own(); job(); print(f'{what:30} {faults() - f:6,} faults, memory in frames +{(own() - m) / 1e6:.1f} MB')
