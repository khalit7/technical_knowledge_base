"""Lesson 7: who waits for whom? The dataset needs 4 ms of computing for each row of a batch of 16, the training step 20 ms. With too few workers the trainer sleeps.
RUN: box -c 8 -C 8-15 -- python3 s07_starving_loader.py"""
import time
import torch
from torch.utils.data import DataLoader, Dataset


def compute(ms):
    end = time.thread_time() + ms / 1000
    while time.thread_time() < end: pass


class Slow(Dataset):
    def __len__(self): return 16 * 40
    def __getitem__(self, i): compute(4); return i


torch.set_num_threads(1)
print('by hand: a batch costs 16 x 4 = 64 ms, a step 20 ms, so 64 / 20 = 3.2: four workers are enough')
for workers in (0, 1, 2, 4, 6):
    batches = iter(DataLoader(Slow(), batch_size=16, num_workers=workers)); next(batches)
    c0, t0, waited = time.process_time(), time.perf_counter(), 0
    for _ in range(39):
        t = time.perf_counter(); next(batches); waited += time.perf_counter() - t; compute(20)
    all_ = time.perf_counter() - t0
    print(f'{workers} workers: the trainer waited for data {100 * waited / all_:3.0f}% of the time, used its CPU {100 * (time.process_time() - c0) / all_:3.0f}%', flush=True)
