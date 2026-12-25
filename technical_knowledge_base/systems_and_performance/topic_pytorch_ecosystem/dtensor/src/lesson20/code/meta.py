import sys
import torch
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.tensor.debug import CommDebugMode
from torch.distributed.tensor.parallel import (
    ColwiseParallel, parallelize_module)

dist.init_process_group("gloo")
rank = dist.get_rank()
mesh = init_device_mesh("cpu", (2,))
with CommDebugMode() as counter:
    with torch.device("meta"):                    # sizes, no numbers
        layer = torch.nn.Linear(4, 2, bias=False)
    parallelize_module(layer, mesh, ColwiseParallel())
    layer.to_empty(device="cpu")                  # room for one slice
    if sys.argv[1] == "simple":
        torch.manual_seed(0)
        layer.reset_parameters()                  # PyTorch's own start
    else:                                         # another seed per rank
        torch.manual_seed(1 + rank)
        with torch.no_grad():                     # the same limits
            layer.weight.to_local().uniform_(-0.5, 0.5)

mine = [round(v, 3) for v in layer.weight.to_local()[0].tolist()]
for r in range(2):
    if r == rank:
        print(f"{sys.argv[1]}, rank {rank}: whole "
              f"{tuple(layer.weight.shape)}, here {mine},",
              f"messages: {counter.get_total_counts()}", flush=True)
    dist.barrier()

dist.destroy_process_group()
