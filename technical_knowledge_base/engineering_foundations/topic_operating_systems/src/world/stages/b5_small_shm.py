"""Lesson 21, broken job 5: "it works on my machine, in the container the first batch fails." WRONG on purpose: big batches travel through /dev/shm, and a container's /dev/shm is a small file system of its own (64 MB in Docker).
Cause in part 6. What tells: df /dev/shm. Cure: docker run --shm-size=1g.
RUN: bash b5_small_shm_run.sh"""
import os, sys
import torch
from torch.utils.data import DataLoader, Dataset


class Big(Dataset):
    def __len__(self): return 64
    def __getitem__(self, i): return torch.ones(500_000)              # 2 MB; a batch of 16 is 32 MB


s = os.statvfs('/dev/shm'); print(f'/dev/shm: {s.f_blocks * s.f_frsize:,} bytes', flush=True)
try:
    for n, batch in enumerate(DataLoader(Big(), batch_size=16, num_workers=2, prefetch_factor=2)): __import__('time').sleep(0.5)
    print('all batches arrived')
except RuntimeError as e: sys.exit(f'RuntimeError: {e}')
