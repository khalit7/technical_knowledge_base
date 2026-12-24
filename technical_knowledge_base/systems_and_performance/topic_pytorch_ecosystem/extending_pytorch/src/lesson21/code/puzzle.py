import torch
import op_a
import op_b
from page import batch, loss_of, optimiser_for  # lesson 7's file
from small import small_gpt

for name, square in [("A", op_a.square), ("B", op_b.square)]:
    model = small_gpt(square)
    optimiser = optimiser_for(model)
    for step in range(300):
        loss = loss_of(model, *batch(step))
        loss.backward()
        optimiser.step()
        optimiser.zero_grad()
        if step in (0, 100, 200, 299):
            print(f"{name} step {step:3d}  loss {loss.item():.4f}")

x = torch.randn(3, 4, requires_grad=True)
for name, square in [("A", op_a.square), ("B", op_b.square)]:
    print(name, torch.library.opcheck(square, (x,)))
