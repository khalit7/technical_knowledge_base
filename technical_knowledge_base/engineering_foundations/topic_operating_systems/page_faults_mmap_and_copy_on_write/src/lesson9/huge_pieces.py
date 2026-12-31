# why the number of faults with huge pages changes from start to start: a huge page must begin at a multiple of 2,097,152
import resource
import numpy as np

HUGE = 2_097_152
faults = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_minflt
a = np.zeros(40_960_000, dtype=np.uint8)
begin = a.ctypes.data
first = -(-(begin // 4096 + 1) * 4096 // HUGE)          # NumPy asks from the next page on
fit = (begin + a.nbytes) // HUGE - first                # whole pieces that fit into the array
before = faults(); a[::4096] = 1; n = faults() - before
print(f'{n} faults; {fit} whole pieces fit; {9_999 - fit * 512} ordinary pages + {fit} huge = {9_999 - fit * 512 + fit}')
