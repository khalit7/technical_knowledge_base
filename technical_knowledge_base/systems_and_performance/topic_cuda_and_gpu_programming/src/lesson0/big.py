"""The same square of 268,435,456 numbers by PyTorch's kernel and by ours, in one program and by one method (kit.card_ms: the median of 21 runs, each between two events).
Both write into an array that is already there."""
import ctypes, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '../world'))
import torch
from kit import *
L = ctypes.CDLL(sys.argv[1]); L.go.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
n = 1 << 28; m = torch.randn(n, device='cuda'); a, b = torch.empty_like(m), torch.empty_like(m)
def theirs(): torch.mul(m, m, out=a)
def ours():
    e = L.go(address(m), address(b), n, stream())
    if e: sys.exit(f'error {e}')
for _ in range(3): print(f"268,435,456 squares | PyTorch's kernel {card_ms(theirs) * 1e3:.0f} us | our kernel {card_ms(ours) * 1e3:.0f} us")
print('the same answers:', torch.equal(a, b))
