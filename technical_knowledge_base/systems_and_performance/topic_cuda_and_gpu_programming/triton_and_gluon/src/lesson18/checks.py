"""Right or wrong: the page's kernels at sizes around the tile, with special values, and with a tile that is too short. Prints one line for each."""
import os, sys
H = os.path.dirname(os.path.realpath(__file__)); sys.path.insert(0, H)
import torch, triton
from kernels18 import square, softmax, softmax_rows, matmul, square_no_mask
D = 'cuda'; torch.manual_seed(1); inf = float('inf')
def same(y, r, tol): both = (y == r) | (y.isnan() & r.isnan()) | ((y - r).abs() <= tol); return (~both).sum().item()
worst = 0
for n in (1, 3, 255, 256, 257, 512, 1000, 1048576 + 5):
    m = torch.full((n + 256,), 7., device=D); x = torch.randn(n, device=D); square[(triton.cdiv(n, 256),)](x, m, n, TILE=256); worst += (m[:n] != x * x).sum().item() + (m[n:] != 7).sum().item()
print('square, 8 sizes: wrong or past the end', worst)
bad = 0; far = 0.
for rows in (1, 7, 8, 9, 65, 2048):
    for cols, tile in ((1, 1), (43, 64), (64, 64), (65, 128), (1000, 1024)):
        x = torch.randn(rows, cols, device=D) * 4; r = x.double().softmax(-1)
        for f in ((lambda m: softmax[(rows,)](x, m, cols, COLS=tile)), (lambda m: softmax_rows[(triton.cdiv(rows, 8),)](x, m, rows, cols, ROWS=8, COLS=tile))):
            m = torch.full((rows * cols + 99,), 7., device=D); f(m); y = m[:rows * cols].view(rows, cols); far = max(far, (y - r).abs().max().item()); bad += (m[rows * cols:] != 7).sum().item()
print(f'softmax, 30 shapes, both kernels: largest difference {far:.1e}, written past the end {bad}')
x = torch.randn(7, 64, device=D); x[0, 3] = 100; x[1, 3] = -200; x[2, 3] = -inf; x[3] = -inf; x[4, 3] = float('nan'); x[5, 3] = inf; r = torch.softmax(x, -1); y = torch.empty_like(x)
softmax[(7,)](x, y, 64, COLS=64); a = same(y, r, 1e-6); softmax_rows[(1,)](x, y, 7, 64, ROWS=8, COLS=64); print('special rows (100, -200, one -inf, all -inf, nan, inf, ordinary): unlike PyTorch', a, same(y, r, 1e-6), '| nan in rows', y.isnan().any(-1).tolist())
x = torch.rand(10, 64, device=D) * 10 - 5; y = torch.full_like(x, 7.); softmax[(10,)](x, y, 64, COLS=32); r = torch.softmax(x, -1); print(f'tile of 32 for rows of 64: no error | row 4 begins {[round(v, 4) for v in y[4, :3].tolist()]} in place of {[round(v, 4) for v in r[4, :3].tolist()]} | places 32 to 63 never written: {(y[:, 32:] == 7).all().item()} | the sum of the first 32: {y[4, :32].sum().item():.4f}')
for t in (5, 1000):
    try: square[(1,)](x, y, 10, TILE=t); print('tile', t, 'accepted')
    except Exception as e: print(f'tile of {t}: {type(e).__name__}: {str(e).strip().splitlines()[-1]}')
w = 0.
for R, K, C in ((1, 1, 1), (63, 31, 65), (64, 32, 64), (65, 33, 63), (200, 130, 150), (512, 256, 1024)):
    a, b = torch.randn(R, K, device=D), torch.randn(K, C, device=D)
    for p, q, how in ((a, b, 'ieee'), (a.half(), b.half(), None), (a.bfloat16(), b.bfloat16(), None)):
        m = torch.full((R * C + 99,), 7., device=D); matmul[(triton.cdiv(R, 64), triton.cdiv(C, 64))](p, q, m, R, K, C, R=64, K=32, C=64, HOW=how); w = max(w, (m[:R * C].view(R, C) - p.double() @ q.double()).abs().max().item()); bad += (m[R * C:] != 7).sum().item()
print(f'matmul, 6 shapes, ieee, float16, bfloat16: largest difference {w:.1e}, written past the end {bad}')
a, b = torch.rand(64, 64, device=D), torch.rand(64, 64, device=D); c = torch.empty(64, 64, device=D)
try: matmul[(1, 1)](a, b, c, 64, 64, 64, R=128, K=64, C=128, HOW=None); print('large tile accepted')
except Exception as e: print(f'tiles of 128 x 64 x 128 in float32: {type(e).__name__}: {e}')
k = matmul[(1, 1)](a, b, c, 64, 64, 64, R=128, K=64, C=128, HOW=None, num_stages=2); print('the same with num_stages=2: accepted, bytes of shared memory', k.metadata.shared)
f = lambda v: torch.tensor(v, device=D).repeat(64, 64)
for v in (.7, .1, 1.3):
    a = f(v)
    matmul[(1, 1)](a, torch.eye(64, device=D), c, 64, 64, 64, R=64, K=32, C=64, HOW=None); print(f'{v} times 1 through tl.dot: {c[0, 0].item():.10f}, float32 holds {a[0, 0].item():.10f}')
