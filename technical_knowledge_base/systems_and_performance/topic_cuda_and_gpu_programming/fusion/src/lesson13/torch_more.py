"""What PyTorch's joined kernels read and launch. "count": the compiled three lines, once under the profiler ncu. "names": what F.scaled_dot_product_attention launches in three ways of calling it."""
import math, sys, torch, torch.nn.functional as F
from torch.nn.attention import sdpa_kernel, SDPBackend
from torch.profiler import profile, ProfilerActivity
d = torch.device('cuda'); hidden = torch.ones(64, 64, dtype=torch.bool, device=d).triu(1)
if sys.argv[1] == 'count':
    c = torch.compile(lambda x: torch.softmax((x * 0.125).masked_fill(hidden, -math.inf), -1)); x = ((torch.arange(2097152 * 64, device=d) * 7 % 23) - 11).float().view(-1, 64, 64)
    for _ in range(2): c(x)
    torch.cuda.synchronize()
else:
    q = torch.randn(8, 4, 64, 64, device=d)
    def names(go):
        go(); torch.cuda.synchronize()
        with profile(activities=[ProfilerActivity.CUDA]) as p: go(); torch.cuda.synchronize()
        return [e.name.replace('void ', '').split('<')[0].split('(')[0].replace('at::native::', '') or e.name[:60] for e in sorted(p.events(), key=lambda e: e.time_range.start) if e.device_type.name == 'CUDA' and 'Sync' not in e.name and 'aten::' not in e.name]
    for kind, go in (('is_causal=True', lambda: F.scaled_dot_product_attention(q, q, q, is_causal=True)), ('attn_mask', lambda: F.scaled_dot_product_attention(q, q, q, attn_mask=~hidden))): n = names(go); print(f'{kind} | {len(n)} |', ' ; '.join(n))
    with sdpa_kernel(SDPBackend.MATH): n = names(lambda: F.scaled_dot_product_attention(q, q, q, is_causal=True)); print(f'math, is_causal=True | {len(n)} |', ' ; '.join(n))
