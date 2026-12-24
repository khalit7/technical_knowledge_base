import contextlib
import torch
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
from alice import TableModel, batch, loss_of  # lesson 5's file

dist.init_process_group("gloo")
rank = dist.get_rank()
gen = torch.Generator().manual_seed(0)
model = TableModel()
ddp = DDP(model)

x, y = batch(gen)                             # 8 windows
mine = slice(4 * rank, 4 * rank + 4)
x, y = x[mine], y[mine]                       # my 4
for i in range(2):                            # 2 pieces of 2
    last = i == 1
    with contextlib.nullcontext() if last else ddp.no_sync():
        piece = slice(2 * i, 2 * i + 2)
        loss = loss_of(ddp, x[piece], y[piece]) / 2
        loss.backward()                       # the last one sends
    slope = model.table.grad[43, 1].item()    # ' ' after 'e'
    print(f"rank {rank}, piece {i}: slope {slope:.6f}", flush=True)

dist.destroy_process_group()
