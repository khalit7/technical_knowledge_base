import torch
import torch.nn.functional as F

x = torch.tensor([[9., 2], [7, 1], [5, 3], [4, 0], [2, 2], [1, 1], [3, 1], [8, 1]])  # the clues
y = torch.tensor([1., 1, 1, 0, 0, 0, 0, 0])                                          # 1 = urgent
w = torch.tensor([0.5, 1.0], requires_grad=True)                                     # the weights
b = torch.tensor(-7.0, requires_grad=True)                                           # the base
opt = torch.optim.SGD([w, b], lr=0.2)

for update in range(20001):
    z = x @ w + b                                        # eight scores
    loss = F.binary_cross_entropy_with_logits(z, y)      # section 3, averaged over the eight
    if update in (0, 1, 20000):
        mistakes = ((z > 0) != (y == 1)).sum().item()
        print(update, " loss", round(loss.item(), 3), " mistakes", mistakes)
    opt.zero_grad(); loss.backward(); opt.step()         # section 4

print("weights", w.data.numpy().round(2), " base", round(b.item(), 2))
maya = torch.tensor([6., 3.])
print("Maya", round(torch.sigmoid(maya @ w + b).item(), 2))
