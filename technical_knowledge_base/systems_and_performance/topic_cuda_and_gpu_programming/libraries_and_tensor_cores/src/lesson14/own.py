"""Our two kernels of section 7 (own.cu) beside PyTorch, both called from Python and timed in the same way."""
import ctypes, sys
import torch.nn.functional as F
from tb import *
lib = ctypes.CDLL(sys.argv[1]); P = lambda t: ctypes.c_void_p(t.data_ptr())
for n in (1000, 100000, 4000000):
    a, b = rnd(n, 4, 4), rnd(n, 4, 4, seed=2); y = torch.empty_like(a); go = lambda: lib.run_small(P(a), P(b), P(y), n); assert go() == 0; want = a @ b
    print(f'{n} products | largest difference {(y - want).abs().max():.1e} | PyTorch {middle(lambda: a @ b):.1f} | launches {len(kernels(lambda: a @ b))} | ours {middle(go):.1f}', flush=True)
del a, b, y, want
n = 4096; x, w, b = rnd(n, n), rnd(n, n, seed=2) / 40, rnd(n, seed=3); y = torch.empty(n, n, device=d); own = lambda tail: lib.run_wide(P(x), P(w), P(b), P(y), n, n, n, tail); T = lambda go: f'{middle(go):.0f}'
assert own(1) == 0; dif = (y - F.gelu(x @ w + b)).abs().max().item(); z = x @ w
print(f'tail | largest difference {dif:.1e} | x @ w {T(lambda: x @ w)} | + b {T(lambda: z + b)} | gelu {T(lambda: F.gelu(z))} | PyTorch, all three {T(lambda: F.gelu(x @ w + b))} | ours, x @ w {T(lambda: own(0))} | ours, all three {T(lambda: own(1))}')
