import resource
import numpy as np

def faults():
    return resource.getrusage(resource.RUSAGE_SELF).ru_minflt

def count(what, job):
    before = faults()
    result = job()
    print(f'{what:36} {faults() - before:6,} faults')
    return result

def write(first, last):   # one byte in each of these pages
    a[first * 4096 : last * 4096 : 4096] = 1

count('nothing', lambda: None)
a = count('40,960,000 bytes asked for',
          lambda: np.zeros(40_960_000, dtype=np.uint8))
count('first write to pages 0 to 2,499', lambda: write(0, 2500))
count('the same pages again', lambda: write(0, 2500))
count('first write to the other 7,500', lambda: write(2500, 10000))
