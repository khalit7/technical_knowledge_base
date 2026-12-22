import torch
import torch.nn.functional as F

x = torch.tensor([2., 1.])
W = torch.tensor([[1., 0.], [0., 1.], [1., -2.]], requires_grad=True)
sat = torch.tensor(2)                                # the row number of the true word

loss = F.cross_entropy(W @ x, sat)                   # sections 1 to 3 in one line
loss.backward()                                      # section 4: fills W.grad
print("loss", round(loss.item(), 3)); print(W.grad)
torch.optim.SGD([W], lr=0.1).step()                  # section 5: W - 0.1 * W.grad
print("loss", round(F.cross_entropy(W @ x, sat).item(), 3)); print(W.data)
