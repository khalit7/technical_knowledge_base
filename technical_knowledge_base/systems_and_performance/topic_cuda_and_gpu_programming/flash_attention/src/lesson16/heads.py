"""Advanced: flash_wide at 1,024 places with fewer heads, so with fewer thread blocks than the card has SMs, and with more. usage: python heads.py <build folder>"""
import ctypes, sys, torch
P = ctypes.c_void_p; ours = ctypes.CDLL(sys.argv[1] + '/kernels.so'); T = 1024; g = torch.Generator('cuda').manual_seed(0); st = P(torch.cuda.current_stream().cuda_stream); E = lambda: torch.cuda.Event(enable_timing=True)
q, k, v = [(torch.rand(32, T, 64, device='cuda', generator=g) * 4 - 2).bfloat16() for _ in range(3)]; o = torch.empty(32, T, 64, device='cuda'); busy = torch.randn(64 << 20, device='cuda'); p = lambda t: P(t.data_ptr())
def middle(w, heads):   # us: ten launches between two events, behind a long kernel; the middle of 21 after 20
    a, b, t = E(), E(), []
    for _ in range(41):
        busy.mul_(1.0); a.record()
        for _ in range(10): assert ours.go(w, p(q), p(k), p(v), p(o), heads, T, None, st) == 0
        b.record(); b.synchronize(); t.append(a.elapsed_time(b) * 100)
    return sorted(t[20:])[10]
for h in (1, 21, 24, 32): print(f'{h} heads, {h * 8} thread blocks | head by head {middle(5, h):.1f} us | longest first {middle(7, h):.1f} us')
