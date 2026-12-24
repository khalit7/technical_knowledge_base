"""Shared by facts.py, trace.py and advanced.py: the split model, the shared calls of a stretch of code (from PyTorch's flight recorder), a value from every rank."""
import json, os, sys
from collections import Counter
from datetime import timedelta
import torch, torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import fully_shard
from torch.distributed.tensor import DTensor
from common import FRWindow, live_bytes_of, mark, profile_memory          # ../../../src/dist/common.py
from model import GPT, GPTConfig, get_batch, make_model, make_optimizer
dist.init_process_group('gloo', timeout=timedelta(seconds=30)); r, w = dist.get_rank(), dist.get_world_size(); cfg = GPTConfig(); mesh = init_device_mesh('cpu', (w,))


def split(m, mesh=mesh, **k):
    for b in m.blocks: fully_shard(b, mesh=mesh, **k)
    return fully_shard(m, mesh=mesh, **k)


def share(s): x, y = get_batch(cfg, s); return x.chunk(w)[r], y.chunk(w)[r]


def calls(fn):
    """What fn() sends: [(kind, bytes brought in, dtype), ...] in order. Rank 0's view."""
    q = FRWindow().start(); out = fn()
    short = {'_all_gather_base': 'gather', '_reduce_scatter_base': 'reduce', 'all_reduce': 'all-reduce'}
    return out, [(short.get(e['profiling_name'].replace('gloo:', ''), e['profiling_name'].replace('gloo:', '')), e['in_bytes'], (e['input_dtypes'] or ['-'])[0]) for e in q.stop()]


def count(c): return {f'{k} {b} {t}': n for (k, b, t), n in Counter(c).items()}
def mean(l): t = l.detach().float().clone(); dist.all_reduce(t); return t.item() / w
def whole(p): return p.full_tensor() if isinstance(p, DTensor) else p
def everybody(v): out = [None] * w; dist.all_gather_object(out, v); return out
def done(d):
    if r == 0: print(json.dumps(d))
    dist.destroy_process_group()
