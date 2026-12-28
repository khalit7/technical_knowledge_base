"""Test bench of the Python runs of lesson 14: the time of a call on the card, and the kernels that it launched."""
import os, re, torch
from torch.profiler import profile, ProfilerActivity
d = torch.device('cuda')
def middle(go, warm=None):                       # µs: the middle of 21 calls between two events, after 20 (small ones: 200) to warm up
    t = []; k = 0; warm = warm or 20
    while len(t) < 21:
        a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True); a.record(); go(); b.record(); b.synchronize(); us = a.elapsed_time(b) * 1000
        if k == 2 and us < 1000: warm = 200
        if k >= warm: t.append(us)
        k += 1
    return sorted(t)[10]
def kernels(go):
    go(); torch.cuda.synchronize()
    with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as p: go(); torch.cuda.synchronize()
    ev = [e for e in p.events() if e.device_type.name == 'CUDA' and 'Sync' not in e.name and 'aten::' not in e.name]
    return [re.sub(r'^void ', '', re.sub(r'\((T1|at|float|c10|cutlass|const|int|unsigned|long).*$', '', e.name)) for e in sorted(ev, key=lambda e: e.time_range.start)]
def rnd(*s, dt=torch.float32, seed=1): return (torch.rand(*s, generator=torch.Generator(d).manual_seed(seed), device=d) * 2 - 1).to(dt)
