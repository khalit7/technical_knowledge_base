"""PyTorch's ReLU on the same five numbers, on the card and on the processor; and maximum, clamp."""
import torch
for d in ("cuda", "cpu"):
    x = torch.tensor([2.5, -1.5, 0, float("-inf"), float("nan")], device=d)
    print(d, "relu", torch.relu(x).tolist(), "clamp", x.clamp(min=0).tolist())
print("sum of nothing", torch.empty(0, device="cuda").sum().item())
