import resource
import numpy as np

table = np.memmap('data.bin', dtype=np.float32, mode='r').reshape(10000, 256)
before = resource.getrusage(resource.RUSAGE_SELF).ru_minflt
table[::4, 0].sum()                              # one number from each of the 2,500 pages
print(resource.getrusage(resource.RUSAGE_SELF).ru_minflt - before, 'faults')
