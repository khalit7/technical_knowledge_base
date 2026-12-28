# softmax over rows of 64 scores: a tile of one row, then a tile of eight rows
import torch
import triton
import triton.language as tl

@triton.jit
def softmax(x, y, cols, COLS: tl.constexpr):
    row = tl.program_id(0)
    c = tl.arange(0, COLS)
    inside = c < cols
    v = tl.load(x + row * cols + c, mask=inside, other=float("-inf"))
    e = tl.exp(v - tl.max(v, axis=0))
    s = tl.sum(e, axis=0)
    tl.store(y + row * cols + c, e / s, mask=inside)

@triton.jit
def softmax_rows(x, y, rows, cols, ROWS: tl.constexpr, COLS: tl.constexpr):
    r = tl.program_id(0) * ROWS + tl.arange(0, ROWS)
    c = tl.arange(0, COLS)
    place = r[:, None] * cols + c[None, :]
    inside = (r[:, None] < rows) & (c[None, :] < cols)
    v = tl.load(x + place, mask=inside, other=float("-inf"))
    e = tl.exp(v - tl.max(v, axis=1, keep_dims=True))
    s = tl.sum(e, axis=1, keep_dims=True)
    tl.store(y + place, e / s, mask=inside)

def time_us(launch):
    times = []
    for k in range(121):
        before = torch.cuda.Event(enable_timing=True)
        after = torch.cuda.Event(enable_timing=True)
        before.record()
        launch()
        after.record()
        after.synchronize()
        times.append(before.elapsed_time(after) * 1000)
    return sorted(times[100:])[10]                   # 100 to warm up, then the middle of 21

rows, cols = 2097152, 64
torch.manual_seed(0)
x = torch.rand(rows, cols, device="cuda") * 10 - 5       # random scores from -5 to 5
x[5, 3] = 100
y = torch.empty_like(x)
right = torch.softmax(x.double(), -1)

one = lambda: softmax[(rows,)](x, y, cols, COLS=64)
eight = lambda: softmax_rows[((rows + 7) // 8,)](x, y, rows, cols, ROWS=8, COLS=64)
for name, launch in (("one row", one), ("eight rows", eight)):
    y.fill_(float("nan"))
    launch()
    print(f"{name}: row 4 begins", [round(v, 4) for v in y[4, :6].tolist()])
    print(f"  largest difference from 64 bits {(y - right).abs().max().item():.1e}, {time_us(launch):.0f} us")
print(f"torch.softmax: {time_us(lambda: torch.softmax(x, -1)):.0f} us")
