"""Lesson 18: softmax and matmul again, in Triton: you write what happens to one tile, the compiler shares it out among threads."""
import os, sys
sys.path.insert(0, os.environ['WORLD'])
import torch, triton, triton.language as tl
from kit import *


@triton.jit
def softmax_rows(x, y, n_rows, n_cols, COLS: tl.constexpr):
    row = tl.program_id(0)                                       # one program per row
    cols = tl.arange(0, COLS); inside = cols < n_cols            # COLS is a power of two; the mask covers a row that is shorter
    v = tl.load(x + row * n_cols + cols, mask=inside, other=float('-inf'))
    e = tl.exp(v - tl.max(v, axis=0))
    tl.store(y + row * n_cols + cols, e / tl.sum(e, axis=0), mask=inside)


@triton.jit
def matmul_tile(a, b, c, rows, inner, cols, TR: tl.constexpr, TK: tl.constexpr, TC: tl.constexpr):
    r = tl.program_id(0) * TR + tl.arange(0, TR); q = tl.program_id(1) * TC + tl.arange(0, TC)
    acc = tl.zeros((TR, TC), dtype=tl.float32)
    for k0 in range(0, inner, TK):
        k = k0 + tl.arange(0, TK)
        A = tl.load(a + r[:, None] * inner + k[None, :], mask=(r[:, None] < rows) & (k[None, :] < inner), other=0.0)
        B = tl.load(b + k[:, None] * cols + q[None, :], mask=(k[:, None] < inner) & (q[None, :] < cols), other=0.0)
        acc = tl.dot(A, B, acc)                                  # half times half: Triton uses the tensor cores
    tl.store(c + r[:, None] * cols + q[None, :], acc, mask=(r[:, None] < rows) & (q[None, :] < cols))


print('triton', triton.__version__)
for rows, cols in ((2048, 64), (1 << 21, 64)):
    x = torch.rand(rows, cols, device='cuda') * 10 - 5; y = torch.empty_like(x)
    go = lambda: softmax_rows[(rows,)](x, y, rows, cols, COLS=64)
    go(); answer(f'softmax, {rows} rows of {cols}', y, x.double().softmax(-1), 'PyTorch in 64 bit')
    report(f'softmax, {rows} rows of {cols}, Triton', card_ms(go), 8 * x.numel(), 4 * x.numel())
    report(f'softmax, {rows} rows of {cols}, PyTorch', card_ms(lambda: torch.softmax(x, -1)), 8 * x.numel(), 4 * x.numel())
for R, K, C in ((512, 256, 1024), (4096, 4096, 4096), (8192, 8192, 8192)):
    a, b = torch.rand(R, K, device='cuda').half() - .5, torch.rand(K, C, device='cuda').half() - .5; c = torch.empty(R, C, device='cuda')
    best = None
    for TR, TK, TC in ((64, 32, 64), (128, 32, 64), (128, 32, 128), (128, 64, 128)):
        go = lambda: matmul_tile[(triton.cdiv(R, TR), triton.cdiv(C, TC))](a, b, c, R, K, C, TR=TR, TK=TK, TC=TC, num_warps=8 if TR * TC > 8192 else 4)
        go(); want = a[:512].double() @ b.double(); d = (c[:512].double() - want).abs().max().item(); ms = card_ms(go)
        if best is None or ms < best[0]: best = (ms, TR, TK, TC, d)
        print(f'  {R} x {K} x {C}, tile {TR} x {TK} x {TC}: {ms * 1e3:.2f} µs, largest difference {d:.3g}')
    TENSOR = 257e12                                              # the tensor cores' limit, measured in s15_tensor_core
    print(f"time | {f'{R} x {K} x {C}, Triton, tile {best[1]} x {best[2]} x {best[3]}':<46s} | {best[0] * 1e3:10.2f} µs | limit {2 * R * K * C / TENSOR * 1e6:8.2f} µs (calculations) | {200 * R * K * C / TENSOR * 1e3 / max(best[0], 1e-9):5.1f} %")
