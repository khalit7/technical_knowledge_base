"""Lesson 22: the small GPT writes tokens. How many kernels does one token start, how long do they work, and what does a CUDA graph save?"""
import os, sys
sys.path.insert(0, os.environ['WORLD'])
import statistics, time
import torch
from torch.profiler import ProfilerActivity, profile
from kit import *
from model import GPTConfig, encode, get_batch, make_model, make_optimizer, train_step

model = make_model(GPTConfig(), 'cuda'); x, y = get_batch(model.cfg, 0, 'cuda'); window = x[:1].clone(); opt = make_optimizer(model)


def kernels(fn):
    """the kernels that really ran on the card: how many, their time together, and the most frequent ones"""
    fn(); fn()
    with profile(activities=[ProfilerActivity.CUDA]) as p: fn(); torch.cuda.synchronize()
    e = [k for k in p.events() if k.device_type.name == 'CUDA' and not k.name.startswith(('Memcpy', 'Memset'))]; count = {}
    for k in e: n = k.name.replace('(anonymous namespace)::', '').split('<')[0].split('(')[0].replace('void ', '').split('::')[-1]; count[n] = count.get(n, 0) + 1
    return len(e), sum(k.device_time for k in e), dict(sorted(count.items(), key=lambda t: -t[1]))


def wall(fn, n=101):
    for _ in range(50): fn()
    torch.cuda.synchronize(); t = []
    for _ in range(n): a = time.perf_counter(); fn(); torch.cuda.synchronize(); t.append(time.perf_counter() - a)
    return statistics.median(t) * 1e6


def token(): 
    with torch.no_grad(): return model(window)[0][0, -1]


for name, fn in (('one written token (window of 64, no memory of earlier ones)', token), ('one training step', lambda: train_step(model, opt, x, y))):
    n, us, count = kernels(fn); t = wall(fn)
    print(f'{name}: {n} kernels, together {us:.0f} µs of work, from call to end {t:.0f} µs'); print('  ' + ', '.join(f'{k} {v}' for k, v in count.items()))

want = token().clone(); graph = torch.cuda.CUDAGraph()
with torch.no_grad(), torch.cuda.graph(graph): out = model(window)[0][0, -1]      # recorded once: the same kernels, the same addresses
graph.replay(); answer('scores from the graph', out, want, 'the same model without a graph')
print(f'time | {"one token, kernel by kernel":<46s} | {wall(token):10.2f} µs\ntime | {"one token, CUDA graph":<46s} | {wall(graph.replay):10.2f} µs')
kept = out; first = kept.clone(); window.copy_(x[1:2]); graph.replay(); torch.cuda.synchronize(); print('a result that was kept has changed after the next start of the graph:', not torch.equal(kept, first))
