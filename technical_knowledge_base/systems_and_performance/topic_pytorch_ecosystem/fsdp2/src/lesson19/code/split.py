import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import fully_shard
from model import GPTConfig, get_batch, make_model, make_optimizer


def build():
    cfg = GPTConfig()
    model = make_model(cfg)
    mesh = init_device_mesh("cpu", (dist.get_world_size(),))
    for block in model.blocks:
        fully_shard(block, mesh=mesh)
    fully_shard(model, mesh=mesh)
    return cfg, model, make_optimizer(model)


def one_step(cfg, model, optimiser, step):     # the loss of all 8 windows
    rank, world_size = dist.get_rank(), dist.get_world_size()
    x, y = get_batch(cfg, step)
    scores, loss = model(x.chunk(world_size)[rank],
                         y.chunk(world_size)[rank])
    loss.backward()
    optimiser.step()
    optimiser.zero_grad()
    mean = loss.detach().clone()
    dist.all_reduce(mean)
    return mean.item() / world_size
