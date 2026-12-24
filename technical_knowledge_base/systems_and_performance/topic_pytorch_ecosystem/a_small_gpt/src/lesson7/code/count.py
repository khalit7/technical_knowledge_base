import torch
from gpt import GPT
from page import batch, loss_of

model = GPT(V=43)
print(sum(p.numel() for p in model.parameters()))
x, y = batch(0)
assert model(x).shape == (8, 64, 43)
loss_of(model, x, y).backward()
print([name for name, p in model.named_parameters() if p.grad is None])
