import torch
from accelerate import Accelerator
from gpt import GPT
from page import batch, chars, loss_of, optimiser_for

accelerator = Accelerator(cpu=True)
torch.manual_seed(0)
model = GPT(len(chars))
optimiser = optimiser_for(model)
model, optimiser = accelerator.prepare(model, optimiser)

for step in range(150):
    x, y = batch(step)
    loss = loss_of(model, x, y)
    accelerator.backward(loss)
    optimiser.step()
    optimiser.zero_grad()
    if step in (0, 1, 2, 10, 50, 149):
        print(f"step {step:3}  loss {loss.item():.4f}")
