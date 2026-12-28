"""Whole attention at the GPT's size (8 x 4 windows of 64 characters), two events, middle of 101, no slopes; and our softmax with and without the rule; the five orders of PyTorch's way back."""
import math, statistics, torch, mine
from small import later, with_our_attention, with_our_softmax, with_pytorch, with_the_library
from torch.profiler import profile, ProfilerActivity
def ev(f):
    for _ in range(200): f()
    t = []
    for _ in range(101): a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True); a.record(); f(); b.record(); b.synchronize(); t.append(a.elapsed_time(b) * 1000)
    return statistics.median(t)
q, k, v = [torch.randn(8, 4, 64, 64, device='cuda') for _ in range(3)]; s = torch.randn(32, 64, 64, device='cuda')
for n, f in (('PyTorch', with_pytorch), ('our softmax', with_our_softmax), ('our attention', with_our_attention), ('one call', with_the_library)): print(f'attention | {n} | {ev(lambda: f(q, k, v)):.2f} us')
with torch.no_grad(): print(f'softmax | rule registered, no slopes wanted | {ev(lambda: mine.softmax(s, .125)):.2f} us')
with torch._C._AutoDispatchBelowAutograd(): print(f'softmax | past the rule | {ev(lambda: mine.softmax(s, .125)):.2f} us')
s.requires_grad_(); print(f'softmax | slopes wanted | {ev(lambda: mine.softmax(s, .125)):.2f} us')
p = (s * .125).masked_fill(later, -math.inf).softmax(-1); g = torch.randn_like(p)
for _ in range(5): torch.autograd.grad(p, s, g, retain_graph=True)
with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as pr: torch.autograd.grad(p, s, g, retain_graph=True); torch.cuda.synchronize()
for e in sorted((e for e in pr.events() if e.device_type.name == 'CUDA' and 'aten::' not in e.name and 'Sync' not in e.name), key=lambda e: e.time_range.start): print('back |', e.name[:190])
