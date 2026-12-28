# x times x minus w: 0 on paper, if w is x times x
import warnings
import torch
import triton
import triton.language as tl

warnings.filterwarnings("ignore", message="TRITON_DEFAULT")   # section 6 quotes it

@triton.jit
def left_over(x, w, y, n, TILE: tl.constexpr):
    i = tl.program_id(0) * TILE + tl.arange(0, TILE)
    v = tl.load(x + i, mask=i < n)
    s = tl.load(w + i, mask=i < n)
    tl.store(y + i, v * v - s, mask=i < n)

x = torch.tensor([0.1, 1.1, 1.5], device="cuda")
w = x * x                                       # rounded and stored
y = torch.empty_like(x)

def show(name, t):
    print(f"{name:24}", [float(f"{v:.2g}") for v in t.tolist()])

show("PyTorch", x * x - w)
left_over[(1,)](x, w, y, 3, TILE=4)
show("Triton", y)
left_over[(1,)](x, w, y, 3, TILE=4, enable_fp_fusion=False)
show("Triton, in two steps", y)
compiled = torch.compile(lambda x, w: x * x - w)
show("torch.compile", compiled(x, w))
root = torch.compile(lambda x, w: (x * x - w).sqrt())
show("torch.compile, sqrt", root(x, w))
