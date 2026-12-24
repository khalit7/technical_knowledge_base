import torch
from torch import Tensor


@torch.library.custom_op("a::square", mutates_args=())
def square(x: Tensor) -> Tensor:              # the forward pass
    return x * x


@square.register_fake
def shape_only(x):                            # shape and type, no numbers
    return torch.empty_like(x)


def keep(ctx, inputs, output):                # what the way back needs
    ctx.save_for_backward(inputs[0])


def backward(ctx, g):                         # g: the slope that arrives
    x, = ctx.saved_tensors
    return g * 2 * x                          # small slope: 2 * x


square.register_autograd(backward, setup_context=keep)
