import torch

dump = torch._C._dispatch_dump("aten::add.Tensor")
kernels = [line.split(":")[0] for line in dump.splitlines()
           if ": registered at" in line and not line.startswith("debug")]
print(len(kernels))
print(", ".join(kernels))
