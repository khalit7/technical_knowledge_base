"""PyTorch's x.sum(0) and x.sum(1) beside our kernels, on the puzzle's matrix, all launched from Python and timed in the same way (world's kit.py: between two events, the middle of 21 after 0.2 s of warming up)."""
import ctypes, os, sys, torch
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)) + '/../../../src/world'); from kit import card_ms, address, stream
L = ctypes.CDLL(sys.argv[1]); rows, cols = 16384, 16000
x = (torch.arange(rows * cols, device='cuda') % 7 - 3).float().view(rows, cols); out = torch.empty(rows, device='cuda')
def ours(way): assert L.launch_sum(way, address(x), address(out), rows, cols, stream()) == 0
for name, f, want in (('PyTorch, x.sum(0), the columns', lambda: x.sum(0), None), ('ours, columns, one thread each', lambda: ours(0), x.sum(0)), ('PyTorch, x.sum(1), the rows', lambda: x.sum(1), None), ('ours, rows, one thread each', lambda: ours(1), x.sum(1)), ('ours, rows, one thread block each', lambda: ours(2), x.sum(1))):
    if want is not None: out.fill_(float('nan')); f(); assert torch.equal(out[:len(want)], want)
    print(f'{name} | {card_ms(f) * 1e3:.0f}')
