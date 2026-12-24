import torch
from torch import Tensor


@torch.library.custom_op("shop::square", mutates_args=())
def square(x: Tensor) -> Tensor:
    return x * x


def program(x):
    return square(x) + 1


x = torch.tensor([3., 5.])
print(program(x))                              # works
print(torch.compile(program)(x))               # stops
