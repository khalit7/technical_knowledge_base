import torch


class Square(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x):
        ctx.save_for_backward(x)
        return x * x

    @staticmethod
    def backward(ctx, g):
        x, = ctx.saved_tensors
        print("backward gets", g.tolist())
        return g * 2 * x


x = torch.tensor([3., 5.], requires_grad=True)
y = Square.apply(x)
loss = 10 * y[0] + 4 * y[1]
loss.backward()
print("result       ", y.tolist())
print("x.grad       ", x.grad.tolist())
