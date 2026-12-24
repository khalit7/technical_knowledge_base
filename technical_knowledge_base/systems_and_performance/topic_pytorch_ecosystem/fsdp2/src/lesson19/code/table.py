import torch
import torch.distributed as dist
import torch.nn as nn
import torch.nn.functional as F
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import fully_shard

dist.init_process_group("gloo")
rank = dist.get_rank()


class Table(nn.Module):
    def __init__(self):
        super().__init__()
        rows = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]])
        self.table = nn.Parameter(rows.log())    # rows 'e', 'h', 's'

    def forward(self, x):
        self.seen = tuple(self.table.shape), type(self.table).__name__
        return self.table[x]


def show(what, value):                           # rank 0, then rank 1
    for r in range(2):
        if r == rank:
            print(f"rank {rank} {what}: {value}", flush=True)
        dist.barrier()


x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])   # seeh, esee
y = torch.tensor([[0, 0, 1, 0], [2, 0, 0, 2]])   # eehe, sees
model = Table()
fully_shard(model, mesh=init_device_mesh("cpu", (2,)))

show("holds", tuple(model.table.to_local().shape))
loss = F.cross_entropy(model(x[rank]), y[rank])
show("calculates with", model.seen)
loss.backward()
part = model.table.grad.to_local()
show("slopes", [[round(v, 4) for v in row] for row in part.tolist()])

dist.destroy_process_group()
