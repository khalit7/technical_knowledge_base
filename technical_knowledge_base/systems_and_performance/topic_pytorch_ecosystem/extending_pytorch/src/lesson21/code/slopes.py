import torch
import op_a
import op_b
from page import batch, loss_of
from small import small_gpt

grads = {}
for name, square in [("right", op_a.square), ("wrong", op_b.square)]:
    model = small_gpt(square)
    loss_of(model, *batch(0)).backward()       # one batch, no update
    grads[name] = {n: p.grad for n, p in model.named_parameters()}

for n in ("blocks.3.mlp.proj.weight", "blocks.3.mlp.fc.weight",
          "blocks.0.mlp.fc.weight"):
    a, b = grads["right"][n], grads["wrong"][n]
    ratio = b / a
    print(f"{n:25} wrong / right: middle half from "
          f"{ratio.quantile(0.25):.3f} to {ratio.quantile(0.75):.3f}")
