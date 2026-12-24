import torch

program = torch.export.load("exported.pt2")   # no gpt.py here
model = program.module()
x = torch.arange(8 * 64).view(8, 64) % 65
with torch.no_grad():
    print(model(x).shape)
    print(model(x[:, :32].clone()).shape)     # 32 characters
