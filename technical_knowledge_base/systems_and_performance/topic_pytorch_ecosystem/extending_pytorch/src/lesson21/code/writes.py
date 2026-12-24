import torch
from torch import Tensor


def write_into(x):                             # code outside PyTorch
    numbers = x.numpy()                        # the same memory
    numbers *= numbers


@torch.library.custom_op("shop::silent", mutates_args=())
def silent(x: Tensor) -> None:                 # says: I write nowhere
    write_into(x)


@torch.library.custom_op("shop::honest", mutates_args=("x",))
def honest(x: Tensor) -> None:                 # says: I write into x
    write_into(x)


for name, op in [("silent", silent), ("honest", honest)]:
    print(getattr(torch.ops.shop, name).default._schema)
    table = torch.tensor([1., 2.], requires_grad=True)
    part = table.exp()                         # its node keeps part
    loss = part.sum()
    op(part.detach())                          # writes over part
    try:
        loss.backward()
        print("slopes", table.grad.tolist())
    except RuntimeError as err:
        print("RuntimeError:", str(err)[:77], "...")
