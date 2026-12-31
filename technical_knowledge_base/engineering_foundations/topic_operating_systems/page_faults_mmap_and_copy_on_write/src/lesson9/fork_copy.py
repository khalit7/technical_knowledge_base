import os, resource, sys
import numpy as np

def faults():
    return resource.getrusage(resource.RUSAGE_SELF).ru_minflt

def own():   # bytes that only this process uses
    total = 0
    for line in open('/proc/self/smaps_rollup'):
        if line.startswith(('Private_Clean', 'Private_Dirty')):
            total += int(line.split()[1]) * 1024
    return total

def report(what, before):
    new = faults() - before
    print(f'{what:34} {new:6,} faults  of its own {own() / 1e6:5.1f} MB')

a = np.ones(40_960_000, dtype=np.uint8)   # 10,000 pages, all in frames
print(f'trainer: of its own {own() / 1e6:.1f} MB', flush=True)

if os.fork() == 0:                               # worker 0
    report('worker 0, just started', faults())
    before = faults()
    a.sum()
    report('worker 0 has read all pages', before)
    before = faults()
    a[:10_240_000:4096] = 2
    report('worker 0 has written 2,500 pages', before)
    sys.stdout.flush()
    os._exit(0)
os.wait()
