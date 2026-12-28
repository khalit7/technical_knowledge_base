"""Sections 0, 3 and 7: what fills the memory of the four lines, a row in which everything is hidden, and which kernel PyTorch takes by itself. usage: python facts.py"""
import ctypes, torch, torch.nn.functional as F, warnings
from torch.nn.attention import SDPBackend as S, sdpa_kernel
from torch.profiler import profile, ProfilerActivity as A
warnings.filterwarnings('ignore'); M = torch.cuda; q, k, v = torch.randn(3, 8, 4, 4096, 64, device='cuda', dtype=torch.bfloat16); later = torch.ones(4096, 4096, dtype=torch.bool, device='cuda').triu(1)
def most(name, f): M.reset_peak_memory_stats(); s = M.memory_allocated(); r = f(); print(f'{name}: at most {(M.max_memory_allocated() - s) / 1e6:.1f} MB more, {(M.memory_allocated() - s) / 1e6:.1f} stay'); return r
x = most('matmul', lambda: q @ k.transpose(2, 3)); x = x / 8; x = x.masked_fill(later, float('-inf')); u = most('softmax', lambda: x.softmax(-1)); o = most('second matmul, scores and shares still there', lambda: u @ v); del x, u, o
m = ~later[:256, :256]; m = m.clone(); m[5] = False; Q, K, V = [t[:1, :, :256] for t in (q, k, v)]
for b in (S.EFFICIENT_ATTENTION, S.CUDNN_ATTENTION):
    with sdpa_kernel(b): print('a row with everything hidden,', b.name, F.scaled_dot_product_attention(Q, K, V, attn_mask=m)[0, 0, 5, :3].tolist())
for n, a in (('is_causal=True', dict(is_causal=True)), ('the same mask as a table', dict(attn_mask=~later))):
    with profile(activities=[A.CPU, A.CUDA]) as p: F.scaled_dot_product_attention(q, k, v, **a); M.synchronize()
    print('PyTorch\'s own choice,', n, '|', next(x.key for x in p.key_averages() if x.key.startswith('aten::_scaled')))
s = torch.tensor([-torch.inf, -torch.inf, 1., 2.]); x = torch.tensor([3., 4., 5., 6.])   # the first piece of two is hidden in full
for start in (-torch.inf, -1e30):
    b, t, o = torch.tensor(start), 0, 0
    for p in (0, 2): now = torch.maximum(b, s[p:p + 2].max()); f, w = torch.exp(b - now), torch.exp(s[p:p + 2] - now); t, o, b = t * f + w.sum(), o * f + (w * x[p:p + 2]).sum(), now
    r, u = (o / t).item(), (s.softmax(0) * x).sum().item(); print(f'first piece hidden, largest starts at {start}:', 'the same as the usual softmax' if abs(r - u) < 1e-6 else r)
