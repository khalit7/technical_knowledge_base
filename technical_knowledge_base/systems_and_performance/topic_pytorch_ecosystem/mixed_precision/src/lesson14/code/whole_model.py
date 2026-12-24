import sys
import torch
from model import GPTConfig, get_batch, make_model, make_optimizer

config = GPTConfig()
model = make_model(config, "cuda").to(getattr(torch, sys.argv[1]))
optimiser = make_optimizer(model)
for step in range(3):
    x, y = get_batch(config, step, "cuda")
    scores, loss = model(x, y)
    loss.backward()
    optimiser.step()
    optimiser.zero_grad()
    print("step", step, "loss", round(loss.item(), 4))
