"""PyTorch's x @ w beside our two kernels, all launched from Python and timed in the same way (the world's kit.py: between two events, the middle of 21 after 0.2 s of warming up). Random numbers from -1 to 1."""
import ctypes, os, sys, torch
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)) + '/../../../src/world'); from kit import card_ms, address, stream
L = ctypes.CDLL(sys.argv[1]); torch.manual_seed(0)
for rows, inner, cols in ((512, 256, 1024), (4096, 4096, 4096)):
    x, w = (torch.rand(s, device='cuda') * 2 - 1 for s in ((rows, inner), (inner, cols))); y = torch.empty(rows, cols, device='cuda'); want = x @ w
    def ours(tiled): assert L.launch(tiled, address(x), address(w), address(y), rows, inner, cols, stream()) == 0
    for name, f in (('PyTorch', lambda: x @ w), ('plain', lambda: ours(0)), ('tiled', lambda: ours(1))):
        d = 0
        if name != 'PyTorch': y.fill_(float('nan')); f(); d = (y - want).abs().max().item()
        print(f'{rows} x {inner} x {cols} | {name} | {card_ms(f) * 1e3:.2f} | largest difference {d:.2g} | largest result {want.abs().max().item():.3g}')
