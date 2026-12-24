import torch

row = torch.tensor([0.624, -1.27, 0.307, 0.052])
scale = row.abs().max() / 127
small = (row / scale).round()
back = small * scale
print("scale", scale)
print("small", small)
print("back ", back)
print("error", (row - back).abs())
