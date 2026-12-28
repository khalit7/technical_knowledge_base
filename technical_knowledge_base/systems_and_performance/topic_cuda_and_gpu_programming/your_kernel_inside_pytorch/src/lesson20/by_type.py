import torch
import mine

print(mine.square(torch.tensor([3.0, 5.0], device="cuda")))
double = torch.tensor([3.0, 5.0], device="cuda", dtype=torch.float64)
print(mine.square(double))

whole = torch.arange(4, device="cuda")
for name, op in [("mine::square", mine.square),
                 ("PyTorch's softmax", lambda t: t.softmax(-1))]:
    try:
        op(whole)
    except RuntimeError as err:
        print(name + ":", str(err).splitlines()[0])
