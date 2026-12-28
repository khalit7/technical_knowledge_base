import torch
import mine

x = torch.zeros(64, 64, device="cuda")
x[3, :4] = torch.tensor([3.0, 8.0, 4.0, 5.0]).log()   # so that exp gives 3, 8, 4, 5
x.requires_grad_()

p = mine.softmax(x, 1.0)                               # f = 1: no scaling
loss = 2 * p[3, 0] - p[3, 1] + 3 * p[3, 2] + p[3, 3]
loss.backward()
print("shares", [round(v, 4) for v in p[3, :4].tolist()])
print("loss  ", round(loss.item(), 4))
print("slopes", [round(v, 4) for v in x.grad[3, :4].tolist()])
