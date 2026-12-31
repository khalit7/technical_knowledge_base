"""Who waits for whom? A batch costs 16 x 4 = 64 ms of CPU time, a step of the trainer 20 ms. For each number of workers: ms per step, and what the trainer did with its time.  loader.py steps workers..."""
import sys, time, torch
from torch.utils.data import DataLoader, Dataset
def compute(ms):
    end = time.thread_time() + ms / 1000
    while time.thread_time() < end: pass
N = int(sys.argv[1])
class Slow(Dataset):
    def __len__(self): return 16 * (N + 12)
    def __getitem__(self, i): compute(4); return i
stat = lambda: {k: int(v) for k, v in (l.split() for l in open('/sys/fs/cgroup/cpu.stat'))}
sched = lambda p='self': [int(x) / 1e9 for x in open(f'/proc/{p}/schedstat').read().split()[:2]]
torch.set_num_threads(1)
for w in map(int, sys.argv[2:]):
    batches = iter(DataLoader(Slow(), batch_size=16, num_workers=w)); next(batches); kids = [k.pid for k in getattr(batches, '_workers', [])]
    a, s, k0, t = stat(), sched(), [sched(p) for p in kids], time.perf_counter()
    for _ in range(N): next(batches); compute(20)
    clock = time.perf_counter() - t; b, e, k1 = stat(), sched(), [sched(p) for p in kids]; run, queue = e[0] - s[0], e[1] - s[1]; mean = lambda i: 100 * sum(y[i] - x[i] for x, y in zip(k0, k1)) / max(1, len(kids)) / clock
    print(f"workers {w}: {1000 * clock / N:.1f} ms per step; trainer on a CPU {100 * run / clock:.0f}%, in the queue {100 * queue / clock:.0f}%, asleep {100 * (clock - run - queue) / clock:.0f}%; a worker on a CPU {mean(0):.0f}%, in the queue {mean(1):.0f}%; CPU {(b['usage_usec'] - a['usage_usec']) / 1e3 / N:.0f} ms per step; stopped {b['nr_throttled'] - a['nr_throttled']} of {b['nr_periods'] - a['nr_periods']}", flush=True)
    del batches
