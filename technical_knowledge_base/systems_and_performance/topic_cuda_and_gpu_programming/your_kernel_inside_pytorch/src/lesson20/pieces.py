import torch
from build import load_mine

load_mine("first", "first.cu")
square = torch.ops.first.square

x = torch.arange(12.0, device="cuda").view(3, 4)
part = x[:, ::2]                       # columns 0 and 2
print("part ", part.tolist())
print("first", square(part).tolist())
print("right", (part * part).tolist())

for name, t in [("whole numbers", torch.arange(4, device="cuda")),
                ("no numbers", x[:0])]:
    try:
        square(t)
    except RuntimeError as err:
        print(name + ":", str(err).splitlines()[0])
