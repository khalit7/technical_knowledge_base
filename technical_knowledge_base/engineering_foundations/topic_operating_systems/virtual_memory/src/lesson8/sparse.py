"""One number in each 2 MiB of a large range: how much memory does it take, with small and with huge pages?"""
import ctypes, mmap

MB2 = 2 * 1024 * 1024


def held():
    for line in open('/proc/self/smaps_rollup'):
        if line.startswith('Rss:'): return int(line.split()[1]) * 1024


for name, advice in (('small', mmap.MADV_NOHUGEPAGE), ('huge', mmap.MADV_HUGEPAGE)):
    m = mmap.mmap(-1, 101 * MB2, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS); m.madvise(advice)
    start = -ctypes.addressof(ctypes.c_char.from_buffer(m)) % MB2          # the first multiple of 2 MiB
    before = held()
    for i in range(100): m[start + i * MB2] = 1
    print(f'{name} pages: 100 bytes written, {held() - before:,} bytes of memory taken')
