"""The combined problem of part 3, run once: VmRSS of trainer and worker 0, faults, and what the container uses (memory.current, anon)."""
import mmap, os, resource, signal, time
def rss(pid='self'):
    return next(int(l.split()[1]) * 1024 / 1e6 for l in open(f'/proc/{pid}/status') if l.startswith('VmRSS'))
def anon(): return next(int(l.split()[1]) / 1e6 for l in open('/sys/fs/cgroup/memory.stat') if l.startswith('anon '))
def faults(): return resource.getrusage(resource.RUSAGE_SELF).ru_minflt
print(f'start {rss():.0f}')
a = mmap.mmap(-1, 4_000_000_000, mmap.MAP_PRIVATE); a.madvise(mmap.MADV_NOHUGEPAGE); f = faults()
for i in range(0, 409_600_000, 4096): a[i] = 1
print(f'1: {rss():.0f} MB, {faults() - f:,} faults')
r = [os.urandom(1000) for i in range(200_000)]; print(f'2: full {rss():.0f}'); r = r[::10]; print(f'2: {rss():.0f} MB')
b = anon(); pid = os.fork()
if pid == 0: time.sleep(30); os._exit(0)
time.sleep(.5); print(f'3: trainer {rss():.0f} worker 0 {rss(pid):.0f}, all processes together use {b:.0f} before and {anon():.0f} after the fork')
a.close(); time.sleep(.5); print(f'4: trainer {rss():.0f} worker 0 {rss(pid):.0f}, together {anon():.0f}')
os.kill(pid, signal.SIGKILL); os.wait(); time.sleep(.5); print(f'worker 0 ended: together {anon():.0f}')
