"""PyTorch's own sum of the same losses: the answer, and for 134,217,728 of them the time between two events, median of 21, as in times.cu."""
import torch
i = torch.arange(1 << 27, device="cuda"); loss = (i * 7 % 23).float() * 0.25; small = loss[:1048576]; del i
print(f"loss.sum() {small.sum().item():.2f}   loss.mean() {small.mean().item():.6f}")
print(f"134,217,728 losses: {loss.sum().item():.2f}")
def us(f, n=21):
    for _ in range(200): f()
    t = []
    for _ in range(n):
        a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True); torch.cuda.synchronize(); a.record(); f(); b.record(); b.synchronize(); t.append(a.elapsed_time(b) * 1000)
    return sorted(t)[n // 2]
print(f"time | PyTorch, 134,217,728 losses | {us(lambda: loss.sum()):.1f} µs"); print("torch", torch.__version__)
