import torch
import mine

x = torch.tensor([3.0, 5.0], device="cuda")
for t in (x.double(), x):
    ok = torch.autograd.gradcheck(mine.square, (t.requires_grad_(),),
                                  raise_exception=False)
    print(t.dtype, "gradcheck says", ok)
