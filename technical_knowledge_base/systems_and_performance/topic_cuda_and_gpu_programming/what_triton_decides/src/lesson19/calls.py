"""energy, call by call: does PyTorch compile, does Inductor search, how often is each candidate launched? usage: calls.py [each] <rows> <rows>x<columns> ... (64 columns if not said; each: dynamic=False, a kernel of its own for each size) | calls.py shares (only for measuring)."""
import sys, time
import torch
from torch._dynamo.utils import counters
from torch._inductor.runtime.benchmarking import InductorBenchmarker
tried = []; timed = InductorBenchmarker.benchmark_gpu
def watched(self, launch, *a, **k):   # every candidate that is timed passes here
    n = [0]
    def one(): n[0] += 1; return launch()
    r = timed(self, one, *a, **k); tried.append(n[0]); return r
InductorBenchmarker.benchmark_gpu = watched
def energy(x): return (x * x).sum(-1)
if sys.argv[1] == 'shares': from shares import shares as f; shape = (32768, 64, 64); sizes = [32768]
else: f = energy; sizes = [a for a in sys.argv[1:] if a[0].isdigit()]; shape = (0, 64)
fast = torch.compile(f, dynamic=False) if 'each' in sys.argv else torch.compile(f); f(torch.randn(64, *shape[1:], device='cuda'))
for rows in sizes:
    r, *c = map(int, str(rows).split('x')); x = torch.randn(r, *(c or shape[1:]), device='cuda'); torch.cuda.synchronize(); tried.clear(); g = counters['stats'].get('unique_graphs', 0); t = time.perf_counter(); fast(x); torch.cuda.synchronize(); t = time.perf_counter() - t
    print(f"rows {rows} | {1000 * t:.1f} ms | compiled {counters['stats'].get('unique_graphs', 0) - g} | tried {len(tried)} | launches {tried}", flush=True)
