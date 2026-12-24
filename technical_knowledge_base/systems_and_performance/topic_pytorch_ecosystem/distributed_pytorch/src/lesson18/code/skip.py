import torch
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
from alice import TableModel, batch, loss_of  # lesson 5's file

dist.init_process_group("gloo")
rank = dist.get_rank()
gen = torch.Generator().manual_seed(0)
ddp = DDP(TableModel())
optimiser = torch.optim.AdamW(ddp.parameters(), lr=0.03)

for step in range(3):
    x, y = batch(gen)
    mine = slice(4 * rank, 4 * rank + 4)
    loss = loss_of(ddp, x[mine], y[mine])
    if rank == 1 and step == 1:
        loss = loss * float("nan")            # a bad batch, on purpose

    bad = (~torch.isfinite(loss)).float()     # 1 if my loss is bad
    dist.all_reduce(bad)                      # every rank asks
    if bad.item() > 0:                        # every rank hears the same
        print(f"rank {rank}: all skip step {step}", flush=True)
        continue

    loss.backward()
    optimiser.step()
    optimiser.zero_grad()
    print(f"rank {rank}: step {step} done", flush=True)

dist.destroy_process_group()
