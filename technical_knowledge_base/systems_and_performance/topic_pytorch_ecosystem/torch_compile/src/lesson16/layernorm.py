"""Section 5: LayerNorm alone on the card, forward and backward, eager and compiled: how many kernels, and how long the card works on them (the profiler's own durations). Is the slope rule in Inductor's table?"""
import json, statistics as S, torch
from torch.profiler import profile, ProfilerActivity as A
from torch._inductor.decomposition import decompositions as D
O = {'backward rule in the table': torch.ops.aten.native_layer_norm_backward.default in D}
def make(): torch.manual_seed(0); return torch.nn.LayerNorm(256).cuda()
for B in (8, 256):
    x = torch.randn(B, 64, 256, device='cuda', requires_grad=True); g = torch.randn(B, 64, 256, device='cuda')
    for n, f in (('eager', make()), ('compiled', torch.compile(make()))):
        for _ in range(5): f(x).backward(g)
        us, count = [], []
        for _ in range(7):
            with profile(activities=[A.CPU, A.CUDA]) as p: f(x).backward(g); torch.cuda.synchronize()
            k = [e for e in p.profiler.kineto_results.events() if str(e.device_type()).endswith('CUDA') and ('void' in e.name() or 'triton' in e.name() or 'kernel' in e.name().lower())]
            us.append(sum(e.duration_ns() for e in k) / 1e3); count.append(len(k))
        O[f'{n} {B}'] = {'kernels': S.median(count), 'us on the card': [round(v, 1) for v in (S.median(us), min(us), max(us))]}
print('JSON ' + json.dumps(O))
