"""Lesson 21, broken job 2: "the first epochs were fine, then the job was gone." WRONG on purpose: the dataset is a Python list of objects; every worker that reads it gets its own copy, page by page.
Cause in part 3. What tells: memory.events (oom_kill), and the workers' own memory that grows. Cure: one array instead of a million objects.
RUN: box -m 1000m -- python3 b2_killed.py"""
import subprocess, sys

JOB = '''
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
import torch
from torch.utils.data import DataLoader, Dataset

class Rows(Dataset):
    def __init__(self, kind): self.rows = [i + 0.5 for i in range(4_000_000)] if kind == "list" else np.arange(4_000_000) + 0.5
    def __len__(self): return 400
    def __getitem__(self, i): return float(sum(self.rows[i * 10_000:(i + 1) * 10_000]))

def own():
    import os, glob
    out = []
    for p in glob.glob("/proc/[0-9]*"):
        try:
            if open(p + "/stat").read().rsplit(")", 1)[1].split()[1] == str(os.getpid()): out.append(sum(int(l.split()[1]) for l in open(p + "/smaps_rollup") if l.startswith("Private_Dirty")) * 1024 // 1_000_000)
        except OSError: pass
    return out

batches = DataLoader(Rows(sys.argv[1]), batch_size=10, num_workers=6, shuffle=True, persistent_workers=True)
for epoch in range(1, 9):
    for batch in batches: pass
    print(f"epoch {epoch}, the workers' own memory in MB: {own()}", flush=True)
print("finished", flush=True)
'''
events = lambda: int(dict(l.split() for l in open('/sys/fs/cgroup/memory.events').read().splitlines())['oom_kill'])
for kind in ('list', 'array'):
    print(f'-- the dataset is one {kind}', flush=True); a = events()
    r = subprocess.run([sys.executable, '-c', JOB, kind], stderr=subprocess.PIPE, text=True)
    print(f"   exit code {r.returncode}; last line of the error: {(r.stderr.strip().splitlines() or ['none'])[-1]}\n   memory.events: oom_kill +{events() - a}", flush=True)
