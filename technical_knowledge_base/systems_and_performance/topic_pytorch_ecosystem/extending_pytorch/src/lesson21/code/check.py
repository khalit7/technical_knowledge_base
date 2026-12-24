import torch
import op_a
import op_b

x = torch.tensor([3., 5.], dtype=torch.float64, requires_grad=True)
print("right:", torch.autograd.gradcheck(op_a.square, (x,)))
try:
    torch.autograd.gradcheck(op_b.square, (x,))
except RuntimeError as err:
    print("wrong:", err)
