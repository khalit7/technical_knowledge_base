import sys
import torch
from page import batch, loss_of
from small import small_gpt

way = sys.argv[1]                              # python pieces.py bare
if way == "plain":
    from own_cpp import plain
    square = plain.square_cpu                  # called past the dispatcher
elif way in ("bare", "fake"):
    import own_cpp
    square = torch.ops.cpp.square
    if way == "fake":
        torch.library.register_fake("cpp::square")(torch.empty_like)
else:
    from whole_op import square                # fake kernel and rule

pieces = []


def count(piece, inputs):                      # stands in for the compiler
    pieces.append(piece)
    return piece                               # runs it unchanged


compiled = torch.compile(small_gpt(square), backend=count)
loss = loss_of(compiled, *batch(0))
loss.backward()
lost = sum(p.grad is None or not p.grad.any()
           for p in compiled.parameters())
print(f"{way:6} loss {loss.item():.4f}  pieces {len(pieces)}  without a slope {lost}")
