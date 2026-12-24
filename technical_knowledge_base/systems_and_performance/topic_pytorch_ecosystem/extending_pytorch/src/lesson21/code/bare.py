import torch
import own_cpp                                 # builds and loads the C++
from page import batch, loss_of
from small import small_gpt

square = torch.ops.cpp.square
print(square(torch.tensor([3., 5.])))

x, y = batch(0)
for name, fn in [("x * x", lambda x: x * x), ("C++", square)]:
    model = small_gpt(fn)
    loss = loss_of(model, x, y)
    loss.backward()
    missing = [n for n, p in model.named_parameters()
               if p.grad is None or not p.grad.any()]  # or zeros
    print(f"{name:6} loss {loss.item():.4f}  without a slope: "
          f"{len(missing)} of {len(list(model.parameters()))}")
print(missing[:4])
