# the square kernel in Triton: 1,000 numbers in tiles of 256
import torch
import triton
import triton.language as tl

@triton.jit
def square(x, y, n, TILE: tl.constexpr):
    pid = tl.program_id(0)
    i = pid * TILE + tl.arange(0, TILE)
    inside = i < n
    v = tl.load(x + i, mask=inside)
    tl.store(y + i, v * v, mask=inside)

n = 1000
x = torch.arange(n, device="cuda") * 0.5
y = torch.empty_like(x)
square[((n + 255) // 256,)](x, y, n, TILE=256)

print(y[:6].tolist())
print("wrong:", (y != x * x).sum().item(), "of", n)
