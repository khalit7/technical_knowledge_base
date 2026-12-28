import torch
from build import load_mine

load_mine("mine", "mine.cu")
square = torch.ops.mine.square
softmax = torch.ops.mine.softmax
softmax_back = torch.ops.mine.softmax_back
attention = torch.ops.mine.attention


def keep_x(ctx, inputs, output):
    ctx.save_for_backward(inputs[0])


def back_square(ctx, g):
    x, = ctx.saved_tensors
    return g * 2 * x


def keep_shares(ctx, inputs, output):
    ctx.save_for_backward(output)              # the shares, not the scores
    ctx.f = inputs[1]


def back_softmax(ctx, g):
    p, = ctx.saved_tensors
    return softmax_back(g, p, ctx.f), None     # None: f has no slope


torch.library.register_autograd("mine::square", back_square, setup_context=keep_x)
torch.library.register_autograd("mine::softmax", back_softmax,
                                setup_context=keep_shares)

# only the shape, for torch.compile
torch.library.register_fake("mine::square")(torch.empty_like)
torch.library.register_fake("mine::softmax")(lambda x, f: torch.empty_like(x))
torch.library.register_fake("mine::softmax_back")(lambda g, p, f: torch.empty_like(p))
torch.library.register_fake("mine::attention")(lambda q, k, v: torch.empty_like(q))
