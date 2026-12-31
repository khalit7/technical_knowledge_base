"""Lesson 11: the same in PyTorch: one big tensor, then small ones, all deleted or one in 40 kept (a list of losses, for example). Each case in a new process.
RUN: box -- python3 s11_tensors.py"""
import ctypes, multiprocessing as mp
import torch

resident = lambda: int(open('/proc/self/statm').read().split()[1]) * 4096 / 1e6


def case(what, size, count, keep):
    torch.ones(250).sum(); start = resident()
    tensors = [torch.ones(size) for _ in range(count)]; full = resident()
    kept = tensors[::keep] if keep else []; del tensors
    after = resident(); ctypes.CDLL(None).malloc_trim(0)              # asks glibc to give back every page that is wholly free
    print(f'{what:42} resident +{full - start:3.0f} MB, {len(kept):5,} kept, the others deleted: +{after - start:3.0f} MB, after malloc_trim +{resident() - start:3.0f} MB', flush=True)


for a in (('1 tensor of 100 MB', 25_000_000, 1, 0), ('100,000 tensors of 1,000 bytes', 250, 100_000, 0), ('100,000 tensors of 1,000 bytes', 250, 100_000, 40), ('1,000 tensors of 100,000 bytes', 25_000, 1_000, 0)):
    p = mp.Process(target=case, args=a); p.start(); p.join()
