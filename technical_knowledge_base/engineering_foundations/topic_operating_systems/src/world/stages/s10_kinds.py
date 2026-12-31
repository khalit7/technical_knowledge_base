"""Lesson 10: the same memory counted in different ways: resident, shared, cached. Limit 600 MB (docker's 600m = 629 MB).
RUN: box -m 600m -- python3 s10_kinds.py"""
import mmap, os, signal, time

MB = 1_000_000
group = lambda: {k: int(v) / 1e6 for k, v in (l.split() for l in open('/sys/fs/cgroup/memory.stat')) if k in ('anon', 'file', 'shmem')}
now = lambda: int(open('/sys/fs/cgroup/memory.current').read()) / 1e6


def process(pid):
    d = {l.split(':')[0]: int(l.split()[1]) * 1024 / 1e6 for l in open(f'/proc/{pid}/smaps_rollup') if l.startswith(('Rss', 'Pss:', 'Private_Dirty', 'Shared_Dirty'))}
    return d['Rss'], d['Pss'], d['Private_Dirty']


data = mmap.mmap(-1, 200 * MB, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS); data.write(b'x' * (200 * MB))
workers = []
for w in (0, 1):
    pid = os.fork()
    if pid == 0:
        for p in range(0, (w + 1) * 20 * MB, 4096): data[p] = 1         # worker 0 changes 20 MB, worker 1 40 MB
        signal.pause()
    workers.append(pid)
time.sleep(1)
rows = [('trainer', os.getpid())] + [(f'worker {i}', p) for i, p in enumerate(workers)]; total = [0, 0, 0]
print(f"{'':10} resident   its share   only its own   (MB)")
for name, pid in rows: r = process(pid); total = [a + b for a, b in zip(total, r)]; print(f'{name:10} {r[0]:8.0f} {r[1]:11.0f} {r[2]:14.0f}')
print(f"{'added up':10} {total[0]:8.0f} {total[1]:11.0f} {total[2]:14.0f}")
g = group(); print(f"the whole container: {now():.0f} MB; programs' own {g['anon']:.0f}, file copies {g['file']:.0f}")
with open('/tmp/big', 'wb') as f:
    for _ in range(9): f.write(bytes(100 * MB))
    f.flush(); os.fsync(f.fileno())
with open('/tmp/big', 'rb') as f:
    while f.read(MB): pass
g = group(); print(f"after writing and reading a file of 900 MB: {now():.0f} MB; programs' own {g['anon']:.0f}, file copies {g['file']:.0f}; nobody killed: file copies give way")
os.remove('/tmp/big'); g = group(); print(f"file deleted: {now():.0f} MB; file copies {g['file']:.0f}")
with open('/dev/shm/batch', 'wb') as f: f.write(bytes(50 * MB))
g = group(); print(f"50 MB in /dev/shm: file copies {g['file']:.0f}, of these in shared memory {g['shmem']:.0f}: these cannot be dropped, there is no disk behind them")
for p in workers: os.kill(p, signal.SIGKILL)
