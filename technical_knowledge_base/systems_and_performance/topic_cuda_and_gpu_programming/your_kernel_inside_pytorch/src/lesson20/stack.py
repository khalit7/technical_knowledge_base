import torch
x = torch.ones(1000, device='cuda', requires_grad=True)   # the first launch fills x
y = x * x                                                 # the second one is ours to look at
