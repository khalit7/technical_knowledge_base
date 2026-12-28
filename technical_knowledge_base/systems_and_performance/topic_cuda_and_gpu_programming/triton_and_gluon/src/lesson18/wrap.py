"""Our Triton softmax between PyTorch lines, line by line and in torch.compile: a plain launch is enough. Then the launches one after another on the card, and the same with the two helpers."""
import os, sys
H = os.path.dirname(os.path.realpath(__file__)); sys.path[:0] = [H, H + '/../../../src/world']
import torch, triton
from torch.library import triton_op, wrap_triton
from kit import card_ms
from kernels18 import softmax_rows

def my_softmax(x):
    y = torch.empty_like(x)
    rows, cols = x.shape
    softmax_rows[(triton.cdiv(rows, 8),)](x, y, rows, cols, ROWS=8, COLS=64)
    return y

def model(x):
    return my_softmax(x * 0.5) + 1.0

@triton_op("lesson18::softmax", mutates_args={})
def named(x: torch.Tensor) -> torch.Tensor:
    y = torch.empty_like(x); rows, cols = x.shape
    wrap_triton(softmax_rows)[(triton.cdiv(rows, 8),)](x, y, rows, cols, ROWS=8, COLS=64)
    return y

fast = torch.compile(model, fullgraph=True); torch.manual_seed(0); x = torch.randn(262144, 64, device='cuda'); r = torch.softmax(x.double() * .5, -1) + 1; off = lambda y: f'{(y - r).abs().max().item():.1e}'
print('largest difference: line by line', off(model(x)), '| torch.compile, whole graph', off(fast(x)), '| with the helpers', off(torch.compile(lambda x: named(x * .5) + 1., fullgraph=True)(x)))
for n, f in (('one after another', model), ('torch.compile', fast)): print(f'x * 0.5, softmax, + 1, 262144 rows | {n} | {card_ms(lambda: f(x)) * 1e3:.2f}')
for n, f in (('one after another', model), ('torch.compile', fast)):
    with torch.profiler.profile(activities=[torch.profiler.ProfilerActivity.CUDA]) as p: f(x); torch.cuda.synchronize()
    print(f'launches | {n} |', ' ; '.join(sorted(e.name[:60] for e in p.events() if 'cuda' in str(e.device_type).lower())[:8]))
