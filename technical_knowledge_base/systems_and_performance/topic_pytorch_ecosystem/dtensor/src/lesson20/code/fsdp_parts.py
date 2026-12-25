import torch
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import fully_shard

dist.init_process_group("gloo")
rank = dist.get_rank()
layer = torch.nn.Linear(4, 2, bias=False)
with torch.no_grad():
    layer.weight.copy_(torch.tensor([[1., 2., 3., 4.],
                                     [3., 1., 2., -3.]]))
fully_shard(layer, mesh=init_device_mesh("cpu", (2,)))    # lesson 19
layer(torch.tensor([[2., 1., -1., 3.]])).sum().backward()

w = layer.weight
if rank == 0:
    print("weight:", type(w.data).__name__, w.placements,
          "here", w.to_local().tolist())
    print("slopes:", type(w.grad).__name__, w.grad.placements,
          "here", w.grad.to_local().tolist())

dist.destroy_process_group()
