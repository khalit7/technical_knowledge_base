"""Lesson 9: a fork copies no memory; a write does, page by page. 40.96 MB = 10,000 pages of the trainer, then worker 0.
RUN: box -- python3 s09_copy_on_write.py"""
import gc, mmap, os, resource

PAGES = 10_000
faults = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_minflt


def mine():                                              # memory that only this process has, in MB
    return sum(int(l.split()[1]) for l in open('/proc/self/smaps_rollup') if l.startswith(('Private_Dirty', 'Private_Clean'))) * 1024 / 1e6


def worker(jobs):
    if os.fork() == 0:
        f, m = faults(), mine(); print(f'  worker 0 right after the fork: {m:5.1f} MB of its own', flush=True)
        for what, job in jobs:
            f = faults(); job(); n = faults() - f
            print(f'  {what:42} faults {n:6,}   of its own {mine():5.1f} MB', flush=True)
        os._exit(0)
    os.wait()


memory = mmap.mmap(-1, PAGES * 4096, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS); memory.madvise(mmap.MADV_NOHUGEPAGE)
for p in range(PAGES): memory[p * 4096] = 1
print(f'the trainer has {mine():.1f} MB of its own', flush=True)
worker([('reads one byte of every page', lambda: [memory[p * 4096] for p in range(PAGES)]),
        ('writes one byte in 2,500 pages', lambda: [memory.__setitem__(p * 4096, 2) for p in range(2_500)])])

print('and a Python list of 500,000 numbers:', flush=True)
numbers = [i + 0.5 for i in range(500_000)]              # each number is an object of 24 bytes with a counter inside
gc.disable()                                             # so that no collector runs in between
worker([('only reads them: sum(numbers)', lambda: sum(numbers)), ('only looks at each: for x in numbers', lambda: [None for x in numbers])])
