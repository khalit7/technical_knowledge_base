# the same search, done by Triton at the first launch
import time
import torch
import triton
import triton.language as tl
from search import TILES, random_matmul

@triton.autotune(
    configs=[triton.Config({"R": R, "C": C, "K": K}, num_warps=4, num_stages=3)
             for R, C, K in TILES],
    key=["rows", "inner", "cols"])
@triton.jit
def matmul(a, b, c, rows, inner, cols, R: tl.constexpr, K: tl.constexpr, C: tl.constexpr, HOW: tl.constexpr):
    row = tl.program_id(0) * R + tl.arange(0, R)
    col = tl.program_id(1) * C + tl.arange(0, C)
    acc = tl.zeros((R, C), dtype=tl.float32)
    for start in range(0, inner, K):
        k = start + tl.arange(0, K)
        in_a = (row[:, None] < rows) & (k[None, :] < inner)
        in_b = (k[:, None] < inner) & (col[None, :] < cols)
        ta = tl.load(a + row[:, None] * inner + k[None, :], mask=in_a, other=0.0)
        tb = tl.load(b + k[:, None] * cols + col[None, :], mask=in_b, other=0.0)
        acc = tl.dot(ta, tb, acc, input_precision=HOW)
    in_c = (row[:, None] < rows) & (col[None, :] < cols)
    tl.store(c + row[:, None] * cols + col[None, :], acc, mask=in_c)

def launch(a, b, c):
    rows, inner, cols = a.shape[0], a.shape[1], b.shape[1]
    grid = lambda chosen: (triton.cdiv(rows, chosen["R"]), triton.cdiv(cols, chosen["C"]))
    matmul[grid](a, b, c, rows, inner, cols, HOW=None)

for shape in ((4096, 4096, 4096), (4096, 4096, 4096), (512, 256, 1024)):
    a, b, right = random_matmul(*shape)
    torch.cuda.synchronize()
    start = time.perf_counter()
    launch(a, b, torch.empty_like(right))
    torch.cuda.synchronize()
    seconds = time.perf_counter() - start
    print(shape, f"{seconds:.4f} s ", {n: matmul.best_config.kwargs[n] for n in "RCK"})
