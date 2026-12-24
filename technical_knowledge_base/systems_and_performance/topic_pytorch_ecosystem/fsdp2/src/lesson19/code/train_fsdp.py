import torch
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import fully_shard
from model import GPTConfig, get_batch, make_model, make_optimizer

dist.init_process_group("gloo")
rank, world_size = dist.get_rank(), dist.get_world_size()
cfg = GPTConfig()
share = cfg.batch_size // world_size               # of 8 windows

model = make_model(cfg)                            # 1 build
mesh = init_device_mesh("cpu", (world_size,))
for block in model.blocks:                         # 2 split
    fully_shard(block, mesh=mesh)
fully_shard(model, mesh=mesh)
optimiser = make_optimizer(model)                  # 3 then the optimiser

for step in range(100):
    x, y = get_batch(cfg, step)
    mine = slice(rank * share, (rank + 1) * share)
    scores, loss = model(x[mine], y[mine])         # every rank calls
    loss.backward()
    norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    optimiser.step()
    optimiser.zero_grad()
    if step in (0, 1, 99):
        mean = loss.detach().clone()
        dist.all_reduce(mean)
        if rank == 0:
            print(f"step {step}: loss {mean.item() / world_size:.4f}, "
                  f"norm {norm.item():.4f}", flush=True)

dist.destroy_process_group()
