import torch
from model import GPTConfig, get_batch, make_model

config = GPTConfig()
model = make_model(config, "cuda")
x, y = get_batch(config, 0, "cuda")
weight = model.blocks[0].mlp.fc.weight
print("parameter before", weight.dtype)
with torch.autocast("cuda", dtype=torch.bfloat16):
    scores, loss = model(x, y)
loss.backward()
print("scores          ", scores.dtype)
print("loss            ", loss.dtype)
print("slope           ", weight.grad.dtype)
print("parameter after ", weight.dtype)
