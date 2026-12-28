"""Lesson 17, section 7: PyTorch's matmul with 16-bit weights, and its own 4-bit matmul (torch._weight_int4pack_mm: a private function, bfloat16 x, a scale and a zero of 16 bits for each group), with 1 to 256 vectors at once. Times: two events on the card, the middle of 21."""
import torch
d = 'cuda'; R, C = 262144, 4096
def ev(f):
    for _ in range(20): f()
    torch.cuda.synchronize(); t = []
    for _ in range(21):
        a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True); a.record(); f(); b.record(); b.synchronize(); t.append(a.elapsed_time(b) * 1000)
    return sorted(t)[10]
torch.manual_seed(0); W = torch.randn(R, C, device=d, dtype=torch.bfloat16) * .02
pk = torch.randint(-2**31, 2**31 - 1, (R // 8, C // 32, 32, 1), dtype=torch.int32, device=d)                       # already in PyTorch's packed order: random codes
for V in (1, 2, 4, 8, 16, 32, 64, 128, 256):
    X = torch.randn(V, C, device=d, dtype=torch.bfloat16); t = [ev(lambda: torch.nn.functional.linear(X, W))]
    for g in (32, 128):
        s = torch.ones(C // g, R, 2, dtype=torch.bfloat16, device=d) * .01; t.append(ev(lambda: torch._weight_int4pack_mm(X, pk, g, s)) if V <= 64 else float('nan'))
    print(f'{V} vectors | 16 bits {t[0]:.0f} | 4 bits, group 32 {t[1]:.0f} | 4 bits, group 128 {t[2]:.0f}', flush=True)
