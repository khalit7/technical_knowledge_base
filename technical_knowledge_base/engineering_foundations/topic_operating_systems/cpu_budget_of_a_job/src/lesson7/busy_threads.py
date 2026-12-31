"""The job of many.py, and who used the CPU time: seconds of each thread (/proc/PID/task/T/schedstat) at step 17, sorted; and the names of the helper threads."""
import os, threading, numpy as np, torch
from torch.utils.data import DataLoader, Dataset
cpu = lambda pid: {int(t): int(open(f'/proc/{pid}/task/{t}/schedstat').read().split()[0]) / 1e9 for t in os.listdir(f'/proc/{pid}/task')}
class Rows(Dataset):
    def __len__(self): return 320
    def __getitem__(self, i):
        a = np.random.rand(200, 200).astype(np.float32); r = torch.from_numpy(a @ a)
        if i == 300: print('a worker, threads known to Python:', [t.name for t in threading.enumerate()], flush=True)
        return r
print('before the fork:', len(os.listdir('/proc/self/task')), 'threads', flush=True); model = torch.nn.Linear(200, 200)
batches = iter(DataLoader(Rows(), batch_size=16, num_workers=4, multiprocessing_context='fork'))
for step, batch in enumerate(batches):
    model(batch).sum().backward()
    if step == 17:
        print('the trainer, threads known to Python:', [t.name for t in threading.enumerate()])
        for name, pid in [('trainer', os.getpid())] + [(f'worker {i}', w.pid) for i, w in enumerate(batches._workers)]:
            c = cpu(pid); main = c.pop(pid); print(f'{name}: main thread {main:.2f} s, {len(c)} others {sum(c.values()):.2f} s, of them over 0.3 s: {sum(x > .3 for x in c.values())}; each:', *[f'{x:.2f}' for x in sorted(c.values(), reverse=True)], flush=True)
