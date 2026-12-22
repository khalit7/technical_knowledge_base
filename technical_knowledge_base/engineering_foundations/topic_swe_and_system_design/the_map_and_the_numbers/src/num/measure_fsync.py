"""Measure the cost of a 4 KiB write on this machine's own SSD, without and with a flush (Linux).
Three modes: write only (it stays in memory, in the page cache), write + fdatasync, write + fsync.
On Linux both calls make the drive empty its volatile cache before they return (the drive reports "write back" and the file
system sends it a flush), so these are durable writes. The file is written once in full first, so no timed write extends it.
Run from src/num: python3 measure_fsync.py <folder on the disk to test>   -> inputs/fsync_local.json"""
import datetime, json, os, statistics, sys, tempfile, time
N, WARM = 2000, 200
D = sys.argv[1]
def run(mode):
    fd, path = tempfile.mkstemp(dir=D)
    buf = os.urandom(4096); ts = []
    try:
        os.pwrite(fd, os.urandom(4096 * 64), 0); os.fsync(fd)
        for i in range(WARM + N):
            t = time.perf_counter()
            os.pwrite(fd, buf, (i % 64) * 4096)
            if mode == 'fsync': os.fsync(fd)
            elif mode == 'fdatasync': os.fdatasync(fd)
            if i >= WARM: ts.append((time.perf_counter() - t) * 1e6)
    finally:
        os.close(fd); os.unlink(path)
    ts.sort()
    return {'n': N, 'median_us': round(statistics.median(ts), 1), 'p99_us': round(ts[int(N * .99) - 1], 1), 'mean_us': round(statistics.mean(ts), 1)}
def rd(p):
    try: return open(p).read().strip()
    except OSError: return None
out = {'date': datetime.date.today().isoformat(), 'machine': 'a 16-core desktop, Linux 6.8, ext4 on a consumer NVMe SSD (PCIe 4)',
       'drive_write_cache': rd('/sys/block/nvme0n1/queue/write_cache'),
       'write_only': run('none'), 'fdatasync': run('fdatasync'), 'fsync': run('fsync')}
json.dump(out, open('inputs/fsync_local.json', 'w'), indent=1); print(json.dumps(out, indent=1))
