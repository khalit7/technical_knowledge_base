import torch
import torch.distributed as dist
import torch.nn.functional as F
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.tensor import Replicate, Shard, distribute_tensor
from torch.distributed.tensor.debug import CommDebugMode
from model import GPTConfig, make_model

dist.init_process_group("gloo")
rank = dist.get_rank()
mesh = init_device_mesh("cpu", (2,))
part = make_model(GPTConfig()).blocks[0].mlp      # two Linear layers
fc, proj = part.fc.weight.detach(), part.proj.weight.detach()
x = distribute_tensor(torch.randn(8, 64, 256), mesh, [Replicate()])

cut = {"results": Shard(0), "inputs": Shard(1)}   # of .weight
for first in cut:
    for second in cut:
        up = distribute_tensor(fc, mesh, [cut[first]])
        down = distribute_tensor(proj, mesh, [cut[second]])
        with CommDebugMode() as counter:
            h = F.gelu(F.linear(x, up))
            y = F.linear(h, down)
            y = y.redistribute(placements=[Replicate()])
        if rank == 0:
            print(f"first cut by {first:7}, second by {second:7}:",
                  f"{counter.get_total_counts()} message(s)", flush=True)

dist.destroy_process_group()
