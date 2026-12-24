import torch
import own_cpp

torch.library.register_fake("cpp::square")(torch.empty_like)


def keep(ctx, inputs, output):
    ctx.save_for_backward(inputs[0])


def backward(ctx, g):
    x, = ctx.saved_tensors
    return g * 2 * x


torch.library.register_autograd("cpp::square", backward,
                                setup_context=keep)
square = torch.ops.cpp.square
