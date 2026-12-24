import torch

filled = torch._C._dispatch_has_computed_kernel_for_dispatch_key

for op in ("aten::add.Tensor", "aten::relu", "aten::_softmax"):
    for key in ("AutogradCPU", "SparseCPU", "CUDA", "CPU"):
        print(f"{op:17} {key:12} {filled(op, key)}")
