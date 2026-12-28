"""Where the time of a launch goes on the processor. First the first launch of a new process whose kernel is kept on the disk (cProfile), then a launch as the page writes it against its last call alone."""
import cProfile, os, pstats, sys, time
H = os.path.dirname(os.path.realpath(__file__)); sys.path.insert(0, H)
import torch
from kernels18 import square
from triton.runtime import driver
x = torch.rand(1000, device='cuda'); y = torch.empty_like(x); torch.cuda.synchronize(); p = cProfile.Profile(); p.enable(); k = square[(4,)](x, y, 1000, TILE=256); p.disable()
S = {f'{os.path.basename(a[0])}:{a[2]}': v[3] * 1e3 for a, v in pstats.Stats(p).stats.items()}
print(f"first launch, kept kernel, ms with the profiler: all {S['jit.py:run']:.0f} | the fingerprint of Triton's own files (cache.py: triton_key) {S['cache.py:triton_key']:.0f}")
def us(f, n=900):
    for _ in range(100): f()
    torch.cuda.synchronize(); t = time.perf_counter()
    for _ in range(n): f()
    t = (time.perf_counter() - t) / n * 1e6; torch.cuda.synchronize(); return t
s = driver.active.get_current_stream(0); m = k.launch_metadata((4, 1, 1), s, x, y, 1000); J = {'as written': lambda: square[(4,)](x, y, 1000, TILE=256), 'only its last call': lambda: k.run(4, 1, 1, s, k.function, k.packed_metadata, m, None, None, x, y, 1000), 'PyTorch': lambda: torch.mul(x, x, out=y)}
for n, f in J.items(): print(f'the processor per launch, us | {n} | {sorted(us(f) for _ in range(5))[2]:.2f}')
