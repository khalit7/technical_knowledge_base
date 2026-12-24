import torch
import torch.distributed as dist
import torch.nn as nn
from torch.nn.parallel import DistributedDataParallel as DDP

dist.init_process_group("gloo")
rank = dist.get_rank()


def show(what, value):                       # one rank after the other
    for r in range(dist.get_world_size()):
        if r == rank:
            print(f"rank {rank}: {what} {value}", flush=True)
        dist.barrier()


def numbers(t):
    return [round(v, 4) for v in t.flatten().tolist()]


torch.manual_seed(rank)                      # two different models
layer = nn.Linear(2, 1, bias=False)
show("weights at first  ", numbers(layer.weight))

model = DDP(layer)
show("weights in DDP    ", numbers(layer.weight))

optimiser = torch.optim.AdamW(model.parameters(), lr=0.1)
x = torch.tensor([[1., 2.]]) if rank == 0 else torch.tensor([[3., -1.]])
own = torch.autograd.grad(layer(x).square().mean(), layer.weight)
show("own slopes        ", numbers(own[0]))    # without DDP
loss = model(x).square().mean()
loss.backward()
show("loss              ", round(loss.item(), 4))
show("slopes in .grad   ", numbers(layer.weight.grad))
optimiser.step()
show("weights after step", numbers(layer.weight))

dist.destroy_process_group()
