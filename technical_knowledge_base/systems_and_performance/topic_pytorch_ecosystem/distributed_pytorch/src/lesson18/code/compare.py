import torch
import torch.distributed as dist
from alice import TableModel

dist.init_process_group("gloo")
rank = dist.get_rank()
model = TableModel()


def same_as_rank_0(model):                    # every rank must call it
    mine = torch.cat([p.detach().flatten() for p in model.parameters()])
    first = mine.clone()
    dist.broadcast(first, src=0)              # now rank 0's numbers
    return torch.equal(mine, first)


print(f"rank {rank}: equal {same_as_rank_0(model)}", flush=True)
if rank == 1:
    with torch.no_grad():
        model.table[0, 0] += 1                # one number, by hand
print(f"rank {rank}: equal {same_as_rank_0(model)}", flush=True)

dist.destroy_process_group()
