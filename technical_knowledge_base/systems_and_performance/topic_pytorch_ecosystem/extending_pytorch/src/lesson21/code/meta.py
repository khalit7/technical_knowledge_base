import torch
from op_a import square

x = torch.tensor([3., 5.])
nothing = x.to("meta")                         # a shape, no numbers
print(nothing)
print(square(nothing))                         # the fake kernel answers
print(torch.compile(lambda t: square(t) + 1)(x))
