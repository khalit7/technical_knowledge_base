import torch
from gpt import GPT
from page import batch, chars, loss_of

torch.manual_seed(0)
model = GPT(V=len(chars))
x, y = batch(0)
print(x.shape, model(x).shape)
print(f"{loss_of(model, x, y).item():.4f}")
