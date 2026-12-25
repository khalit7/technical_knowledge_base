import torch

p = torch.nn.Parameter(torch.zeros(2))
for slopes in ([3., 4.], [0.3, 0.4]):
    p.grad = torch.tensor(slopes)
    length = torch.nn.utils.clip_grad_norm_([p], max_norm=1.0)
    after = [round(v, 4) for v in p.grad.tolist()]
    print(f"length {length:.1f}  slopes {slopes} -> {after}")
