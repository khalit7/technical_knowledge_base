import torch
from gpt import GPT
from page import batch, chars, loss_of, optimiser_for

torch.manual_seed(0)
model = GPT(len(chars))
optimiser = optimiser_for(model)

for step in range(150):
    x, y = batch(step)
    loss = loss_of(model, x, y)
    loss.backward()
    optimiser.step()
    optimiser.zero_grad()
    if step in (0, 1, 2, 10, 50, 149):
        print(f"step {step:3}  loss {loss.item():.4f}")
