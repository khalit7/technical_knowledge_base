import sys
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import fully_shard
from torch.nn.parallel import DistributedDataParallel as DDP
from model import GPTConfig, get_batch, make_model, make_optimizer

dist.init_process_group("gloo")
rank, world_size = dist.get_rank(), dist.get_world_size()
cfg = GPTConfig()                          # 4 blocks, width 256
model = make_model(cfg)

if sys.argv[1] == "ddp":
    net = DDP(model)                       # lesson 18
    held = sum(p.nbytes for p in model.parameters())
else:
    mesh = init_device_mesh("cpu", (world_size,))
    for block in model.blocks:             # this lesson
        fully_shard(block, mesh=mesh)
    net = fully_shard(model, mesh=mesh)
    held = sum(p.to_local().nbytes for p in model.parameters())
optimiser = make_optimizer(model)

for r in range(world_size):                # one rank after the other
    if r == rank:
        print(f"rank {rank} holds {held:,} bytes", flush=True)
    dist.barrier()

for step in range(3):
    x, y = get_batch(cfg, step * world_size + rank)   # my 8 windows
    scores, loss = net(x, y)
    loss.backward()
    optimiser.step()
    optimiser.zero_grad()
    mean = loss.detach().clone()
    dist.all_reduce(mean)                  # the mean over the ranks
    if rank == 0:
        print(f"step {step}: loss {mean.item() / world_size:.4f}")

dist.destroy_process_group()
