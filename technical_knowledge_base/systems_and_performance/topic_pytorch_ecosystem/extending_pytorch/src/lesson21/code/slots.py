import torch
from torch import Tensor


@torch.library.custom_op("shop::square", mutates_args=())
def square(x: Tensor) -> Tensor:
    return x * x


print(torch.ops.shop.square.default._schema)
filled = torch._C._dispatch_has_computed_kernel_for_dispatch_key
for key in ("AutogradCPU", "CPU", "CUDA", "SparseCPU"):
    print(f"{key:12} {filled('shop::square', key)}")

print(square(torch.tensor([3., 5.])))
