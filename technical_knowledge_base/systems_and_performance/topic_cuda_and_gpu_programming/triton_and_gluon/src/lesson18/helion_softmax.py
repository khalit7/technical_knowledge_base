"""The same softmax in Helion: no tile in the text. effort 'none': no search, one default choice."""
import os, sys
H = os.path.dirname(os.path.realpath(__file__)); sys.path[:0] = [H, H + '/../../../src/world']
import torch, helion, helion.language as hl
from kit import card_ms
from kernels18 import softmax_rows

@helion.kernel(autotune_effort="none")
def softmax(x: torch.Tensor) -> torch.Tensor:
    rows, cols = x.size()
    y = torch.empty_like(x)
    for r in hl.tile(rows):
        v = x[r, :]
        e = torch.exp(v - torch.amax(v, dim=1, keepdim=True))
        y[r, :] = e / torch.sum(e, dim=1, keepdim=True)
    return y

rows = 2097152; x = torch.rand(rows, 64, device='cuda') * 10 - 5; z = torch.empty_like(x); y = softmax(x); r = x.double().softmax(-1)
print('helion', helion.__version__ if hasattr(helion, '__version__') else '', '| largest difference from 64 bits', f'{(y - r).abs().max().item():.1e}'); del r
f = {'Helion, no search': lambda: softmax(x), 'Triton, 8 rows': lambda: softmax_rows[(rows // 8,)](x, z, rows, 64, ROWS=8, COLS=64), 'PyTorch': lambda: torch.softmax(x, -1)}
for n, g in f.items(): print(f'softmax {rows} | {n} | {card_ms(g) * 1e3:.2f}')
if len(sys.argv) > 1: c = softmax.bind([x]); print(c.to_triton_code(c.config_spec().default_config()))
