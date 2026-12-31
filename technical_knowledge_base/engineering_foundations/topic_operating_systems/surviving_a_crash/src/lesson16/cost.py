import os, sys, time

def disk():        # write requests and flushes the disk has finished
    n = open('/sys/block/vdb/stat').read().split()
    return int(n[4]), int(n[15]), int(n[6]) * 512

def measure(what, f):
    os.sync(); time.sleep(.3); a = disk(); t = time.perf_counter(); f(); t = time.perf_counter() - t; b = disk()
    print(f'{what}: {t:.4f} s, writes {b[0]-a[0]}, flushes {b[1]-a[1]}, bytes {b[2]-a[2]:,}', flush=True)

big = bytes(10_000_000)
def plain():
    with open('big', 'wb') as f: f.write(big)
def synced():
    with open('big2', 'wb') as f:
        f.write(big); f.flush(); os.fsync(f.fileno())
line = b'x' * 99 + b'\n'
def each(sync):
    f = open('log' , 'wb', buffering=0)
    for _ in range(100):
        f.write(line)
        sync(f.fileno())
def once():
    f = open('log1', 'wb', buffering=0)
    for _ in range(100): f.write(line)
    os.fsync(f.fileno())
for x in ('big','big2','log','log1','same'):
    if os.path.exists(x): os.remove(x)
page = bytes(4096)
def over(sync):
    f = os.open('same', os.O_WRONLY)
    for _ in range(100):
        os.pwrite(f, page, 0); sync(f)
open('same', 'wb').write(page); os.sync()
measure('10 MB, write only', plain); os.sync()
measure('10 MB, write and fsync', synced)
measure('100 lines, fsync after each', lambda: each(os.fsync))
measure('100 lines, fdatasync after each', lambda: each(os.fdatasync))
measure('100 lines, one fsync', once)
measure('100 overwrites, fsync', lambda: over(os.fsync))
measure('100 overwrites, fdatasync', lambda: over(os.fdatasync))
