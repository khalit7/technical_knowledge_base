"""The times of lesson 18, one program start: python measure.py <libcuda18.so>. Every time: 21 launches between two events after 0.2 s of warming up, the middle one (kit.py of the world)."""
import ctypes, os, sys
H = os.path.dirname(os.path.realpath(__file__)); sys.path[:0] = [H, H + '/../../../src/world']
import torch, triton, triton.language as tl
from kit import card_ms, address as A
from kernels18 import square, square_no_mask, softmax, softmax_rows, matmul, nothing
L = ctypes.CDLL(sys.argv[1]); us = lambda f: card_ms(f) * 1e3
def say(name, f): print(f'{name} | {us(f):.2f}', flush=True)
def off(y, r): return f'{(y.double() - r).abs().max().item():.1e}'
N = 1 << 28; x = torch.rand(N, device='cuda'); y = torch.empty_like(x)
say('square 268435456 | CUDA', lambda: L.run_square(A(x), A(y), N)); say('square 268435456 | PyTorch', lambda: torch.mul(x, x, out=y))
for t in (64, 256, 1024): say(f'square 268435456 | Triton, tile {t}', lambda: square[(triton.cdiv(N, t),)](x, y, N, TILE=t))
say('square 268435456 | Triton, tile 256, no mask', lambda: square_no_mask[(N // 256,)](x, y, N, TILE=256))
del x, y
for rows in (2048, 2097152):
    x = torch.rand(rows, 64, device='cuda') * 10 - 5; y = torch.empty_like(x); r = x.double().softmax(-1)
    L.run_softmax(A(x), A(y), rows); e = off(y, r); say(f'softmax {rows} | CUDA', lambda: L.run_softmax(A(x), A(y), rows)); print('  off', e)
    say(f'softmax {rows} | PyTorch', lambda: torch.softmax(x, -1))
    softmax[(rows,)](x, y, 64, COLS=64); e = off(y, r); say(f'softmax {rows} | Triton, 1 row', lambda: softmax[(rows,)](x, y, 64, COLS=64)); print('  off', e)
    for q in (2, 4, 8, 16, 32, 64):
        f = lambda: softmax_rows[(triton.cdiv(rows, q),)](x, y, rows, 64, ROWS=q, COLS=64); f(); e = off(y, r); say(f'softmax {rows} | Triton, {q} rows', f); print('  off', e)
x.zero_(); say('softmax 2097152 zeros | Triton, 1 row', lambda: softmax[(rows,)](x, y, 64, COLS=64))
for p in (1, 2048, 262144, 1048576, 2097152): say(f'nothing | {p} programs', lambda: nothing[(p,)](x, p))
for R, K, C in ((512, 256, 1024), (4096, 4096, 4096)):
    torch.manual_seed(0); a, b = torch.rand(R, K, device='cuda'), torch.rand(K, C, device='cuda'); c = torch.empty(R, C, device='cuda'); grid = (triton.cdiv(R, 64), triton.cdiv(C, 64)); s = f'matmul {R} x {K} x {C}'
    for name, p, q in (('float32', a, b), ('float16', a.half(), b.half())):
        r = p[:512].double() @ q.double(); o_ = c if name == 'float32' else c.half(); rel = lambda o: f'{((o[:512].double() - r).abs() / r).max().item():.1e}'
        print(f'{s} | PyTorch, {name} | {us(lambda: p @ q):.2f} | {rel(p @ q)}', flush=True)
        for how in (None, 'ieee', 'tf32x3') if name == 'float32' else (None,):
            f = lambda: matmul[grid](p, q, o_, R, K, C, R=64, K=32, C=64, HOW=how); f(); e = rel(o_); print(f'{s} | Triton, {name}, {how or "default"} | {us(f):.2f} | {e}', flush=True)
del a, b, c, p, q, o_
