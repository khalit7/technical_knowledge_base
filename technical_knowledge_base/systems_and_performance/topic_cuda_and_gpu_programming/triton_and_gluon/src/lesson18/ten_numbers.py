# ten numbers in tiles of 4, with the mask and without it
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

# WRONG: no mask
@triton.jit
def square_no_mask(x, y, n, TILE: tl.constexpr):
    pid = tl.program_id(0)
    i = pid * TILE + tl.arange(0, TILE)
    v = tl.load(x + i)
    tl.store(y + i, v * v)

ten = [1.5, -2, 3, 0.5, -4, 5, 2.5, -1, 6, -3.5]
x = torch.tensor(ten, device="cuda")
for name, kernel in (("with the mask", square), ("without the mask", square_no_mask)):
    memory = torch.full((12,), 7.0, device="cuda")   # twelve places, a 7 in each
    y = memory[:10]                                  # ours are the first ten
    kernel[(3,)](x, y, 10, TILE=4)
    print(name)
    print("ours:", y.tolist())
    print("the two places behind it:", memory[10:].tolist())
