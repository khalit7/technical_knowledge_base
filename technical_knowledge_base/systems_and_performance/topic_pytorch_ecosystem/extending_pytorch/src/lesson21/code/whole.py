import torch
from whole_op import square

x = torch.tensor([3., 5.], dtype=torch.float64, requires_grad=True)
print("gradcheck", torch.autograd.gradcheck(square, (x,)))
for test, result in torch.library.opcheck(square, (x,)).items():
    print(f"{test:27} {result}")
