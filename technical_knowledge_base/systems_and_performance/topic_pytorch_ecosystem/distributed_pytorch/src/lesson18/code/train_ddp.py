import torch
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
from alice import TableModel, batch, loss_of
from evaluate import evaluate

dist.init_process_group("gloo")                    # 1 meet the others
rank, world_size = dist.get_rank(), dist.get_world_size()
share = 8 // world_size                            # 4 windows each

gen = torch.Generator().manual_seed(0)
model = TableModel()
ddp = DDP(model)                                   # 2 wrap the model
optimiser = torch.optim.AdamW(model.parameters(), lr=0.03,
                              weight_decay=0.0)

for step in range(1000):
    x, y = batch(gen)                              # the same 8 windows
    mine = slice(rank * share, (rank + 1) * share)
    x, y = x[mine], y[mine]                        # 3 only my share
    loss = loss_of(ddp, x, y)                      # ddp, not model
    loss.backward()                                # averages the slopes
    optimiser.step()
    optimiser.zero_grad()
    if (step + 1) % 500 == 0:
        mean = loss.detach().clone()
        dist.all_reduce(mean)                      # 4 every rank calls
        mean /= world_size
        print(f"rank {rank}, step {step}: my loss {loss.item():.4f}, "
              f"mean of all {mean.item():.4f}", flush=True)
        if rank == 0:                              # 5 one rank only
            print(f"validation {evaluate(model):.4f}", flush=True)
            torch.save(model.state_dict(), "table.pt")

dist.destroy_process_group()
