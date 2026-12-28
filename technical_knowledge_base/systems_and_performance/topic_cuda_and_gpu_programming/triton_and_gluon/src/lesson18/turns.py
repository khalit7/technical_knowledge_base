# each number has its own count of turns
import triton
import triton.language as tl

@triton.jit
def follow(x, y, turns, n, TILE: tl.constexpr):
    i = tl.program_id(0) * TILE + tl.arange(0, TILE)
    inside = i < n
    v = tl.load(x + i, mask=inside, other=0.0)
    left = tl.load(turns + i, mask=inside, other=0)
    for k in range(0, tl.max(left, axis=0)):
        v = tl.where(k < left, v * 0.99 + 0.01, v)
    tl.store(y + i, v, mask=inside)
