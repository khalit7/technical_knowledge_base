import torch

weight = torch.full((1, 1), 300.0, device="cuda")
one = torch.ones(1, 1, device="cuda")
with torch.autocast("cuda", dtype=torch.float16):
    h = one @ weight
    print("h     ", h.item(), h.dtype)
    print("h * h ", (h * h).item(), (h * h).dtype)
    print("h ** 2", (h ** 2).item(), (h ** 2).dtype)
