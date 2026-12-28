import torch
import mine

x = torch.tensor([3.0], device="cuda", requires_grad=True)
loss = 2 * mine.square(x).sum()        # so the slope that comes in is 2
loss.backward()
print(x.grad)
