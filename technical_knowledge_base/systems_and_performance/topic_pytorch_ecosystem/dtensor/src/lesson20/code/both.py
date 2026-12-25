import torch
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import fully_shard
from torch.distributed.tensor.parallel import (
    ColwiseParallel, RowwiseParallel, parallelize_module)
from model import GPTConfig, get_batch, make_model, make_optimizer

dist.init_process_group("gloo")                   # 4 ranks
rank = dist.get_rank()
mesh = init_device_mesh("cpu", (2, 2), mesh_dim_names=("data", "layer"))
cfg = GPTConfig()
model = make_model(cfg)
for block in model.blocks:                        # 1 share the layers
    parallelize_module(block.mlp, mesh["layer"], {
        "fc": ColwiseParallel(), "proj": RowwiseParallel()})
for block in model.blocks:                        # 2 cut every slice again
    fully_shard(block, mesh=mesh["data"])
fully_shard(model, mesh=mesh["data"])
optimiser = make_optimizer(model)                 # 3 then the optimiser

if rank == 0:
    w = model.blocks[0].mlp.proj.weight
    print("mesh", mesh.mesh.tolist())
    print("proj.weight", tuple(w.shape), "here", tuple(w.to_local().shape))
    print(w.placements)

share = mesh["data"].get_local_rank()             # 0 or 1, not the rank
for step in range(3):
    x, y = get_batch(cfg, step)
    scores, loss = model(x.chunk(2)[share], y.chunk(2)[share])
    loss.backward()
    optimiser.step()
    optimiser.zero_grad()
    mean = loss.detach().clone()
    dist.all_reduce(mean)
    if rank == 0:
        print(f"step {step}: loss {mean.item() / 4:.4f}", flush=True)

dist.destroy_process_group()
