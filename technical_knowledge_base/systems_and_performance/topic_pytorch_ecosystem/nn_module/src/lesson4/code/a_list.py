import torch
import torch.nn.functional as F

x = torch.tensor([2, 0, 0, 1, 0, 2, 0, 0])    # now:  s e e h e s e e
y = torch.tensor([0, 0, 1, 0, 2, 0, 0, 2])    # next: e e h e s e e s
table = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]]).log()
second = torch.tensor([[1., 0., 2.], [0., 1., 1.], [1., -1., 1.]])
learned = [table, second]                     # the list, kept by hand
for t in learned:
    t.requires_grad = True
for step in range(3):
    loss = F.cross_entropy(table[x] @ second, y)
    print(f"step {step}  loss {loss.item():.4f}")
    loss.backward()
    with torch.no_grad():
        for t in learned:
            t -= 0.5 * t.grad                 # the update
    for t in learned:
        t.grad = None                         # clear
