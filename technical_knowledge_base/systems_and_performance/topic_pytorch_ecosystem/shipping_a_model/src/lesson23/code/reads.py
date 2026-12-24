import torch
from book import chars
from trained import apart, model, x


def text(row):
    return repr("".join(chars[i] for i in row))


package = torch._inductor.aoti_load_package("package.pt2")
columns = x.t().contiguous()
turned = columns.t()
print("strides:", x.stride(), "and", turned.stride())
as_stored = columns.view(8, 64)               # the storage, row by row
print("text 0:      ", text(x[0, :32]))
print("package read:", text(as_stored[0, :32]))
print(f"{apart(package(turned), model(as_stored)):.6f}")
print(f"{apart(package(turned.contiguous()), model(x)):.6f}")
