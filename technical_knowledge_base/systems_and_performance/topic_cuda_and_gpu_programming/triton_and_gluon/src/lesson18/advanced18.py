"""One value of the Advanced tab again: softmax over 256 rows of 65,536 scores. One start."""
import os, sys
H = os.path.dirname(os.path.realpath(__file__)); sys.path[:0] = [H, H + '/../../../src/world']
import torch
from kit import card_ms
from kernels18 import softmax
torch.manual_seed(0); x = torch.randn(256, 65536, device='cuda'); y = torch.empty_like(x)
for w in (4, 8): print(f'65536 columns | Triton, {w} warps | {card_ms(lambda: softmax[(256,)](x, y, 65536, COLS=65536, num_warps=w)):.3f}')
print(f'65536 columns | torch.softmax | {card_ms(lambda: torch.softmax(x, -1)):.3f}')
