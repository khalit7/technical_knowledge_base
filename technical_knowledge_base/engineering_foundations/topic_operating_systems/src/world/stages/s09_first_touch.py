"""Lesson 9: memory is promised first and given at the first touch. 40,960,000 bytes = 10,000 pages.
RUN: box -- python3 s09_first_touch.py"""
import mmap, resource

PAGES, KIND = 10_000, mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS
faults = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_minflt
resident = lambda: int(open('/proc/self/statm').read().split()[1]) * 4096 / 1e6
rows, n0, r0 = [], faults(), resident()


def note(what):
    global n0
    n = faults(); rows.append((what, n - n0, resident() - r0)); n0 = faults()


note('nothing')
m = mmap.mmap(-1, PAGES * 4096, flags=KIND); m.madvise(mmap.MADV_NOHUGEPAGE); note('40.96 MB asked for')
for p in range(0, 2_500): m[p * 4096] = 1
note('one byte written in each of the first 2,500 pages')
for p in range(0, 2_500): m[p * 4096] = 2
note('the same again')
for p in range(2_500, 10_000): m[p * 4096] = 1
note('the other 7,500 pages')
h = mmap.mmap(-1, 42 << 20, flags=KIND); h.madvise(mmap.MADV_HUGEPAGE); note('44 MB more asked for, huge pages allowed')
for p in range(0, 42 << 20, 4096): h[p] = 1
note('one byte written every 4,096 bytes of it (10,752 places)')
for what, f, mb in rows: print(f'{what:62} faults {f:6,}   resident {mb:+6.1f} MB')
