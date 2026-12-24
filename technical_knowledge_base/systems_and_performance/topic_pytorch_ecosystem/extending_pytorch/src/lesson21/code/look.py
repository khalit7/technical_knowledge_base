import torch
from page import batch, loss_of
from small import small_gpt
from whole_op import square                    # the operator to look at


def slopes(fn, compiled):
    model = small_gpt(fn)
    run = torch.compile(model) if compiled else model
    loss_of(run, *batch(0)).backward()
    return {n: p.grad for n, p in model.named_parameters()}


slow = slopes(lambda x: x * x, False)          # PyTorch's own operators
for compiled in (False, True):
    mine = slopes(square, compiled)
    none = [n for n in mine if mine[n] is None or not mine[n].any()]
    worst = max(((mine[n] - slow[n]).norm() / slow[n].norm()).item()
                for n in slow if n not in none)
    print(f"compiled {compiled!s:5}  no slope: {len(none):2}  "
          f"largest difference: {worst:.0e}")
