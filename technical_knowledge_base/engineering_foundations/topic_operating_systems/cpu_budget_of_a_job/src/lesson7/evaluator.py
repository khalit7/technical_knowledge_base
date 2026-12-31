"""The optional problem of part 2: 8 workers (a batch costs 32 x 10 ms), a trainer (50 ms per step, one thread), limit 4; alone, with an evaluator (one endless loop) in the same container, and with that at nice 10."""
import multiprocessing as mp, os, sys, time, torch
from torch.utils.data import DataLoader, Dataset
def compute(ms):
    end = time.thread_time() + ms / 1000
    while time.thread_time() < end: pass
def busy():
    while True: pass
N = 60
class Slow(Dataset):
    def __len__(self): return 32 * (N + 30)
    def __getitem__(self, i): compute(10); return i
stat = lambda: {k: int(v) for k, v in (l.split() for l in open('/sys/fs/cgroup/cpu.stat'))}
used = lambda p: int(open(f'/proc/{p}/schedstat').read().split()[0]) / 1e9
torch.set_num_threads(1)
for name, ev, nice in (('alone', 0, 0), ('with an evaluator', 1, 0), ('evaluator at nice 10', 1, 10)):
    batches = iter(DataLoader(Slow(), batch_size=32, num_workers=8)); next(batches); p = None
    if ev:
        p = mp.Process(target=busy, daemon=True); p.start()
        if nice: os.setpriority(os.PRIO_PROCESS, p.pid, nice)
    for _ in range(12): next(batches); compute(50)      # warm-up: uses up what the workers had prepared
    e, a, t = used(p.pid) if p else 0, stat(), time.perf_counter()
    for _ in range(N): next(batches); compute(50)
    clock = time.perf_counter() - t; b = stat()
    print(f"{name}: {1000 * clock / N:.1f} ms per step; evaluator {(used(p.pid) - e) / clock if p else 0:.2f} CPUs; group {(b['usage_usec'] - a['usage_usec']) / 1e6 / clock:.2f} CPUs; stopped {b['nr_throttled'] - a['nr_throttled']} of {b['nr_periods'] - a['nr_periods']}", flush=True)
    if p: p.kill(); p.join()
    del batches
