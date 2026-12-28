"""All kernels of the lesson beside PyTorch's, in one program and by one method. usage: python measure.py <build folder> [once <what>]   (once: one launch each, for the profiler)"""
import ctypes, os, sys, warnings, torch, torch.nn.functional as F
from torch.nn.attention import SDPBackend as S, sdpa_kernel
warnings.filterwarnings('ignore'); B = sys.argv[1]; once = len(sys.argv) > 2; P = ctypes.c_void_p; H = 32
ours = ctypes.CDLL(B + '/kernels.so'); ptr = lambda t: P(t.data_ptr()); st = P(torch.cuda.current_stream().cuda_stream); E = lambda: torch.cuda.Event(enable_timing=True)
def good(e): assert e == 0, e
busy = torch.randn(64 << 20, device='cuda')
def middle(f, small):   # us: the middle of 21 after 20. Small ones: ten launches between two events, in the queue behind a long kernel, so that the processor's time does not count
    rep = 10 if small else 1
    a, b, t = E(), E(), []
    for _ in range(41):
        if small: busy.mul_(1.0)
        a.record(); r = [f() for _ in range(rep)]; b.record(); b.synchronize(); t.append(a.elapsed_time(b) * 1000 / rep); del r
    return sorted(t[20:])[10]
def data(T): g = torch.Generator('cuda').manual_seed(0); return [(torch.rand(H, T, 64, device='cuda', generator=g) * 4 - 2).bfloat16() for _ in range(3)]
def right(q, k, v, T):   # 64 bits, head by head
    later = torch.ones(T, T, device='cuda', dtype=torch.bool).triu(1); return torch.stack([(q[h].double() @ k[h].double().T / 8).masked_fill_(later, float('-inf')).softmax(-1) @ v[h].double() for h in range(H)])
OURS = ['flash', 'flash, no tile left out', 'flash, the mask as a table', 'WRONG: flash without the correction', 'flash, longest first', 'flash_wide', 'flash_wide, last queries first, head after head', 'flash_wide, longest first',
        'TEST, wrong results: a quarter of the dealing', 'TEST, wrong results: no exp', 'TEST: 64 threads, 32 queries for each warp', 'TEST: 256 threads, 16 queries for each warp']
def run(T, only=None):
    q, k, v = data(T); o = torch.empty(H, T, 64, device='cuda'); seen = torch.ones(T, T, device='cuda', dtype=torch.bool).tril(); want = None if once else right(q, k, v, T); torch.cuda.empty_cache()
    def go(name, f):
        if only and only not in name: return
        if once: f(); torch.cuda.synchronize(); return
        o.fill_(float('nan')); r = f(); r = o if r is None else r[0]; d = (r.double() - want).abs(); us = middle(f, T <= 1024); print(f'{T} | {name} | {us:.2f} us | largest difference {d.max().item():.2g} | middle one {d.median().item():.2g} | above 0.02: {(~(d <= .02)).sum().item()} of {d.numel()}', flush=True)
    for w, n in enumerate(OURS):
        if w < 5 or T >= 128 and w < 8 or T == 4096: go(n, lambda: good(ours.go(w, ptr(q), ptr(k), ptr(v), ptr(o), H, T, ptr(seen), st)))
    Q, K, V = q[None], k[None], v[None]
    for b, n in ((S.FLASH_ATTENTION, 'PyTorch flash'), (S.EFFICIENT_ATTENTION, 'PyTorch efficient'), (S.CUDNN_ATTENTION, 'PyTorch cuDNN')):
        for m, a in (('is_causal', dict(is_causal=True)), ('no mask', {}), ('mask tensor', dict(attn_mask=seen))):
            if b == S.FLASH_ATTENTION and m == 'mask tensor': continue
            def f():
                with sdpa_kernel(b): return F.scaled_dot_product_attention(Q, K, V, **a)
            go(f'{n}, {m}', f)
    if T in (64, 1024, 4096):
        pl = ctypes.CDLL(f'{B}/plain_{T}.so'); t = torch.empty(H, T, T, device='cuda'); u = torch.empty(H, T, T, device='cuda', dtype=torch.bfloat16)
        go('plain, four kernels', lambda: good(pl.go(15, ptr(q), ptr(k), ptr(v), ptr(t), ptr(u), ptr(o), st)))
if once: run(4096, sys.argv[3])
else: [run(T) for T in (64, 1024, 4096)]
