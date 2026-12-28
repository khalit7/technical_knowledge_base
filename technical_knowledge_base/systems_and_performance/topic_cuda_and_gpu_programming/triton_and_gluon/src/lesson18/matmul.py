# matmul in Triton: each program makes a tile of the result
import torch
import triton
import triton.language as tl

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

def run(a, b, how=None):
    rows, inner = a.shape
    cols = b.shape[1]
    c = torch.empty(rows, cols, device="cuda")
    grid = (triton.cdiv(rows, 64), triton.cdiv(cols, 64))        # cdiv: divide and round up
    matmul[grid](a, b, c, rows, inner, cols, R=64, K=32, C=64, HOW=how)
    return c

# the wide layer of the GPT: (512 x 256) @ (256 x 1024)
torch.manual_seed(0)
a = torch.rand(512, 256, device="cuda")
b = torch.rand(256, 1024, device="cuda")
right = a.double() @ b.double()
for name, c in (("PyTorch", a @ b), ("Triton", run(a, b)), ('Triton, "ieee"', run(a, b, "ieee"))):
    print(f"{name:15} {c[0, 0].item():.5f}   largest relative error {((c - right) / right).abs().max().item():.1e}")
print(f"{'64 bits':15} {right[0, 0].item():.5f}")

a, b = torch.full((64, 256), 0.7, device="cuda"), torch.full((256, 64), 0.7, device="cuda")
print("0.7 x 0.7, 256 times: PyTorch", round((a @ b)[0, 0].item(), 4), " Triton", round(run(a, b)[0, 0].item(), 4))
