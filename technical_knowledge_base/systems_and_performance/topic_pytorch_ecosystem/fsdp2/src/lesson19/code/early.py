import sys
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import fully_shard
from model import GPTConfig, get_batch, make_model, make_optimizer

dist.init_process_group("gloo")
rank = dist.get_rank()
cfg = GPTConfig()
model = make_model(cfg)
early = sys.argv[1] == "early"
if early:
    optimiser = make_optimizer(model)      # too early
mesh = init_device_mesh("cpu", (dist.get_world_size(),))
for block in model.blocks:
    fully_shard(block, mesh=mesh)
fully_shard(model, mesh=mesh)
if not early:
    optimiser = make_optimizer(model)      # after the split

x, y = get_batch(cfg, rank)
for step in range(4):                      # the same batch each time
    scores, loss = model(x, y)
    loss.backward()
    optimiser.step()
    optimiser.zero_grad()
    if rank == 0:
        print(f"step {step}: loss {loss.item():.4f}", flush=True)

dist.destroy_process_group()
