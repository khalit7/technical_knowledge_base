"""Which lines of PyTorch start a kernel on the card, and how many? Then one training step of the small GPT, part by part.
Counted by torch.profiler: every kernel that ran on the card, without copies and fills."""
import os, sys, time, statistics
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '../world'))
import torch, torch.nn.functional as F
from torch.profiler import ProfilerActivity, profile
from kit import *
from model import GPTConfig, get_batch, make_model, make_optimizer


def count(fn):
    fn(); fn()
    with profile(activities=[ProfilerActivity.CUDA]) as p: fn(); torch.cuda.synchronize()
    return [k.name for k in p.events() if k.device_type.name == 'CUDA' and not k.name.startswith(('Memcpy', 'Memset'))]


x = torch.randn(512, 256, device='cuda'); w = torch.randn(256, 1024, device='cuda'); s = torch.randn(2048, 64, device='cuda'); m = torch.randn(1000000, device='cuda')
for line in ('m * m', 'x + x', 'F.gelu(x)', 'F.layer_norm(x, (256,))', 'F.softmax(s, dim=-1)', 'x @ w', 'x.view(8, 64, 256)', 'x.transpose(0, 1)', 'x[0]', 'x.sum()'):
    names = count(lambda: eval(line)); print(f'line | {line:<24s} | {len(names)} | {"; ".join(n[:90] for n in names)}')

model = make_model(GPTConfig(), 'cuda'); X, Y = get_batch(model.cfg, 0, 'cuda'); opt = make_optimizer(model)
def forward(): return model(X, Y)[1]
def both(): opt.zero_grad(); forward().backward()
def step(): both(); opt.step()
f, b, a = (len(count(g)) for g in (forward, both, step))
print(f'training step of the small GPT, {sum(p.numel() for p in model.parameters()):,} numbers | forward with the loss {f} | backward {b - f} | optimiser {a - b} | together {a}')

ms = [card_ms(lambda: m * m) * 1e3 for _ in range(3)]; print('time | m * m, one million numbers, PyTorch, between two events, three times:', *(f'{t:.2f}' for t in ms), 'µs')
def wall(fn, n=101):
    for _ in range(50): fn()
    t = []
    for _ in range(n): torch.cuda.synchronize(); a = time.perf_counter(); fn(); torch.cuda.synchronize(); t.append(time.perf_counter() - a)
    return statistics.median(t) * 1e6
c = m.cpu(); torch.set_num_threads(1)
print(f'time | m * m, stopwatch with waiting: {wall(lambda: m * m):.1f} µs; the same line on the processor, one core: {wall(lambda: c * c):.1f} µs')
l = c.tolist(); t = []
for _ in range(5): a = time.perf_counter(); r = [v * v for v in l]; t.append(time.perf_counter() - a)
print(f'time | the loop in Python itself, [v * v for v in l]: {statistics.median(t) * 1e3:.1f} ms')
