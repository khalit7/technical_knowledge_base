# a search for the tile of our matmul: try, measure, keep the fastest
import torch
import triton
import triton.language as tl
from queue_time import time_us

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

def launch(a, b, c, R, C, K, warps=4, stages=3):
    rows, inner, cols = a.shape[0], a.shape[1], b.shape[1]
    grid = (triton.cdiv(rows, R), triton.cdiv(cols, C))      # cdiv: divide and round up
    return matmul[grid](a, b, c, rows, inner, cols, R=R, K=K, C=C, HOW=None,
                        num_warps=warps, num_stages=stages)

TILES = [(16, 16, 32), (32, 32, 32), (64, 64, 32), (64, 64, 64),
         (64, 128, 64), (128, 64, 64), (128, 128, 32), (128, 128, 64)]

def random_matmul(rows, inner, cols):
    torch.manual_seed(0)
    a = torch.rand(rows, inner, device="cuda").half()        # half: float16
    b = torch.rand(inner, cols, device="cuda").half()
    return a, b, a @ b

if __name__ == "__main__":
    for shape, in_a_row in (((4096, 4096, 4096), 1), ((512, 256, 1024), 50)):
        a, b, right = random_matmul(*shape)
        print(shape, f" PyTorch {time_us(lambda: a @ b, in_a_row):.1f} us")
        found = {}
        for R, C, K in TILES:
            c = torch.zeros_like(right)
            launch(a, b, c, R, C, K)
            wrong = ((c.float() - right.float()).abs() > 0.002 * right.float()).sum().item()
            found[R, C, K] = time_us(lambda: launch(a, b, c, R, C, K), in_a_row)
            print(f"  R={R:<3} C={C:<3} K={K}  {found[R, C, K]:7.1f} us  wrong: {wrong}")
        print("  fastest:", min(found, key=found.get))
