import torch

filled = torch._C._dispatch_has_computed_kernel_for_dispatch_key
for op in ("aten::softmax.int", "aten::_softmax"):
    print(op, "SparseCPU", filled(op, "SparseCPU"))
