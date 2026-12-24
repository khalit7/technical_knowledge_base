import torch
from alice import batch, loss_of
from loop import new_run

torch.use_deterministic_algorithms(True)        # see section 6
model, optimiser, gen = new_run()
x, y = batch(gen)                               # 8 windows
loss_of(model, x, y).backward()                 # all at once, to compare
whole = model.table.grad.clone()
optimiser.zero_grad()

for few_x, few_y in zip(x.chunk(4), y.chunk(4)):    # 4 pieces of 2 windows
    loss = loss_of(model, few_x, few_y) / 4         # a quarter of the piece's mean
    loss.backward()                                 # adds to .grad
print("largest slope     ", whole.abs().max().item())
print("largest difference", (model.table.grad - whole).abs().max().item())
optimiser.step()                                # one update for all four
optimiser.zero_grad()                           # and only now: clear
