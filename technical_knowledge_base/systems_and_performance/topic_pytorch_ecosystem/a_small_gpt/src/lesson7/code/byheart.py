import torch
from gpt import GPT
from page import batch, loss_of, optimiser_for

torch.manual_seed(0)
model = GPT(V=43)
optimiser = optimiser_for(model)
x, y = batch(0)                          # one batch, always the same
for step in range(300):
    loss = loss_of(model, x, y)
    loss.backward()
    optimiser.step()
    optimiser.zero_grad()
    if step in (0, 50, 299):
        print(f"step {step:3d}  loss {loss.item():.4f}")
