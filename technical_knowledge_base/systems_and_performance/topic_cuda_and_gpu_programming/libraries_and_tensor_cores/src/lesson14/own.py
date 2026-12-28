"""Our two kernels of section 7 (own.cu) beside PyTorch, both called from Python and timed in the same way."""
import ctypes, json, os, sys, tempfile, time
os.environ["TORCHINDUCTOR_CACHE_DIR"] = tempfile.mkdtemp()     # an empty cache, so that the first call really compiles
import torch.nn.functional as F
from tb import *
lib = ctypes.CDLL(sys.argv[1]); P = lambda t: ctypes.c_void_p(t.data_ptr())
line = lambda a, b: (a.unsqueeze(3) * b.unsqueeze(1)).sum(2)     # each row of A times each column of B, added over the inner index
def grid(go):                                                   # thread blocks, threads in each, and the µs of the kernel alone, without starting it (the profiler; middle of 21)
    with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as p: [go() for _ in range(21)]; torch.cuda.synchronize()
    with tempfile.NamedTemporaryFile(suffix='.json') as f: p.export_chrome_trace(f.name); k = [(e['args']['grid'], e['args']['block'], e['dur']) for e in json.load(open(f.name))['traceEvents'] if e.get('cat') == 'kernel']; return *k[0][:2], round(sorted(x[2] for x in k)[len(k) // 2], 1)
for n in (1000, 100000, 4000000):
    a, b = rnd(n, 4, 4), rnd(n, 4, 4, seed=2); y = torch.empty_like(a); go = lambda: lib.run_small(P(a), P(b), P(y), n); assert go() == 0; want = a @ b
    print(f'{n} products | largest difference {(y - want).abs().max():.1e} | PyTorch {middle(lambda: a @ b):.1f} | launches {len(kernels(lambda: a @ b))} | ours {middle(go):.1f}', flush=True)
    c = torch.compile(line, dynamic=False); t = time.time(); z = c(a, b); torch.cuda.synchronize(); t = time.time() - t
    print(f'{n} compiled line | largest difference {(z - want).abs().max():.1e} | {middle(lambda: c(a, b)):.1f} | not compiled {middle(lambda: line(a, b)):.1f} | first call {t:.1f} s | {" ; ".join(kernels(lambda: c(a, b)))} {grid(lambda: c(a, b))} | @: {grid(lambda: a @ b)} | ours: {grid(go)}', flush=True); del z
del a, b, y, want
n = 4096; x, w, b = rnd(n, n), rnd(n, n, seed=2) / 40, rnd(n, seed=3); y = torch.empty(n, n, device=d); own = lambda tail: lib.run_wide(P(x), P(w), P(b), P(y), n, n, n, tail); T = lambda go: f'{middle(go):.0f}'
assert own(1) == 0; dif = (y - F.gelu(x @ w + b)).abs().max().item(); z = x @ w
print(f'tail | largest difference {dif:.1e} | x @ w {T(lambda: x @ w)} | + b {T(lambda: z + b)} | gelu {T(lambda: F.gelu(z))} | PyTorch, all three {T(lambda: F.gelu(x @ w + b))} | ours, x @ w {T(lambda: own(0))} | ours, all three {T(lambda: own(1))}')
