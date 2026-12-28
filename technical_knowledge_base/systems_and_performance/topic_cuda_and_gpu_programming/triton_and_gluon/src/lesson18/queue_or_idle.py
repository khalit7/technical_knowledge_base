"""Two questions about a time. (1) wrap.py's model line by line and compiled: on an idle card, and behind a long kernel, so that the card always has orders waiting. (2) The one-row softmax in a new process: the first launches, and after steady load. Also the row that section 6 draws."""
import os, sys, time
H = os.path.dirname(os.path.realpath(__file__)); sys.path[:0] = [H, H + '/../../../src/world']
import torch
from kernels18 import softmax, softmax_rows
def ev(): return torch.cuda.Event(enable_timing=True)
def us(f, first=None):
    if first: first()
    a, b = ev(), ev(); a.record(); f(); b.record(); b.synchronize(); return a.elapsed_time(b) * 1e3
rows = 2097152; torch.manual_seed(0); x = torch.rand(rows, 64, device='cuda') * 10 - 5; y = torch.empty_like(x); r = x[4].tolist()
print('row 4 of softmax.py | largest of scores 0 to 31', f'{max(r[:32]):.2f}', '| 32 to 63', f'{max(r[32:]):.2f}')
one = lambda: softmax[(rows,)](x, y, 64, COLS=64); one(); torch.cuda.synchronize(); time.sleep(1); T = []; t0 = time.perf_counter()
while time.perf_counter() - t0 < 1.5: m = us(one); T.append((time.perf_counter() - t0, m))
mid = lambda v: sorted(v)[len(v) // 2]
for a, b in ((0, .1), (.5, 1), (1, 1.5)): print(f'one row, {a} to {b} s of steady load | {mid([m for t, m in T if a <= t < b]):.1f}')
def my(x):
    y = torch.empty_like(x); softmax_rows[(x.shape[0] // 8,)](x, y, *x.shape, ROWS=8, COLS=64); return y
def model(x): return my(x * 0.5) + 1.0
fast = torch.compile(model); z = torch.randn(262144, 64, device='cuda'); long = lambda: [softmax_rows[(rows // 8,)](x, y, rows, 64, ROWS=8, COLS=64) for _ in range(3)]
for f in (model, fast):
    for _ in range(300): f(z); torch.cuda.synchronize()
for name, first in (('idle card', None), ('card with a queue', long)):
    for n, f in (('line by line', model), ('compiled', fast)): print(f'262144 rows | {name} | {n} | {mid([us(lambda: f(z), first) for _ in range(41)]):.1f}')
