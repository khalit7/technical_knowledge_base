from datetime import timedelta
import torch
import torch.distributed as dist
import torch.nn as nn
from torch.nn.parallel import DistributedDataParallel as DDP

dist.init_process_group("gloo", timeout=timedelta(seconds=5))
rank = dist.get_rank()


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.first = nn.Linear(2, 2)
        self.extra = nn.Linear(2, 2)           # not always used

    def forward(self, x, use_extra):
        x = self.first(x)
        return self.extra(x) if use_extra else x


model = DDP(Model())
for step in range(2):
    out = model(torch.ones(1, 2), use_extra=(rank == 0))
    out.sum().backward()
    print(f"rank {rank}: step {step} done", flush=True)
