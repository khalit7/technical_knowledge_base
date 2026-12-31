"""Lesson 15: the dataset read twice: cold (nothing of it in memory), then warm. How many bytes come from the disk? Only in the guest may we empty the page cache.
RUN: guest -D disk.img -S 256M -- 'mkfs.ext4 -q /dev/vdb && mkdir -p /mnt/d && mount /dev/vdb /mnt/d && python3 make_data.py /mnt/d/data.bin && python3 s15_cold_warm.py'"""
import mmap, os, time

FILE, SIZE = '/mnt/d/data.bin', 10_240_000


def from_disk():                                         # /sys/block/vdb/stat: requests read, ..., sectors (512 bytes) read
    n = open('/sys/block/vdb/stat').read().split(); return int(n[0]), int(n[2]) * 512


def forget(): os.sync(); open('/proc/sys/vm/drop_caches', 'w').write('3')


def cached():                                            # which of the file's pages are in memory? mincore answers with one byte per page
    import ctypes
    with open(FILE, 'rb') as f: m = mmap.mmap(f.fileno(), 0, flags=mmap.MAP_PRIVATE, prot=mmap.PROT_READ | mmap.PROT_WRITE)
    v = (ctypes.c_ubyte * (SIZE // 4096))(); ctypes.CDLL(None).mincore(ctypes.c_void_p(ctypes.addressof(ctypes.c_char.from_buffer(m))), ctypes.c_size_t(SIZE), v); return sum(b & 1 for b in v)


def epoch(name):
    before, (r0, b0), t = cached(), from_disk(), time.perf_counter()
    with open(FILE, 'rb', buffering=0) as f:
        calls = 1
        while f.read(4096): calls += 1
    ms = 1000 * (time.perf_counter() - t); r1, b1 = from_disk()
    print(f'{name}: {before:5,} of 2,500 pages in memory before; {calls:,} read calls; from the disk {b1 - b0:>10,} bytes in {r1 - r0} requests; rough {ms:.1f} ms')


forget(); epoch('epoch 1, cold'); epoch('epoch 2, warm'); epoch('epoch 3, warm'); forget(); epoch('cold again   ')
with open('/mnt/d/new', 'wb') as f:                      # and the other way: written is not yet on the disk
    dirty = lambda: int(next(l.split()[1] for l in open('/proc/meminfo') if l.startswith('Dirty'))) * 1024
    w = lambda: int(open('/sys/block/vdb/stat').read().split()[6]) * 512
    w0, d0 = w(), dirty(); f.write(bytes(SIZE)); f.flush()
    print(f'10,240,000 bytes written: on the disk {w() - w0:,}, waiting in memory +{dirty() - d0:,}')
    os.fsync(f.fileno()); print(f'after fsync:              on the disk {w() - w0:,}, waiting in memory +{max(0, dirty() - d0):,}')
