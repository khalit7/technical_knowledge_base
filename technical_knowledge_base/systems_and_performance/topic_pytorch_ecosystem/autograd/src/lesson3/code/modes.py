import torch
from hand import x, new_table

table = new_table()
table.requires_grad = True
with torch.no_grad():
    a = table[x]
with torch.inference_mode():
    b = table[x]
print(a.requires_grad, b.requires_grad, torch.equal(a, b))

weight = torch.ones(3, requires_grad=True)    # another tensor to learn
(a * weight).sum().backward()
print(weight.grad)
(b * weight).sum().backward()
