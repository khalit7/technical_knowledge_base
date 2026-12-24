"""Lesson 18. Two processes, half of the batch each: after averaging, their slopes are those of one process with the whole batch.

    sh ranks/run.sh ranks/two_ranks.py
"""
import numpy as np
import torch
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel
import by_hand
from stage1_tensors import batch, chars
from stage3_module import TableModel

torch.set_num_threads(2)
dist.init_process_group('gloo')
rank, ranks = dist.get_rank(), dist.get_world_size()


def slope_of(model, x, y):
    model.zero_grad()
    model(x, y)[1].backward()
    return next(model.parameters()).grad.clone()


def say(*words):
    for r in range(ranks):                         # one rank after the other, so that the lines do not mix
        if r == rank:
            print(f'rank {rank}:', *words, flush=True)
        dist.barrier()


# the by-hand example: rank 0 takes the first window, rank 1 the second
model = TableModel(3).double()
model.table.data = torch.tensor(by_hand.SCORES, dtype=torch.float64)
x, y = torch.tensor(by_hand.X), torch.tensor(by_hand.Y)
mine = slope_of(model, x[rank:rank + 1], y[rank:rank + 1])
say("slopes of row 'e' from its own window", [round(v, 5) for v in mine[0].tolist()])
dist.all_reduce(mine)                              # the sum over the ranks, on every rank
mine /= ranks
say("the average of both ranks            ", [round(v, 5) for v in mine[0].tolist()], ' one process with both windows', [round(v, 5) for v in slope_of(model, x, y)[0].tolist()])
assert torch.allclose(mine, slope_of(model, x, y), atol=1e-15)

# the first page: 300 steps, DDP on two ranks against stage 3 in one process
for dtype in (torch.float64, torch.float32):
    alone, both = TableModel(len(chars)).to(dtype), DistributedDataParallel(TableModel(len(chars)).to(dtype))
    rng, most = np.random.default_rng(0), 0.
    for step in range(300):
        x, y = batch(rng)                          # the same batch on both ranks ...
        a = slope_of(alone, x, y)
        b = slope_of(both, x[4 * rank:4 * rank + 4], y[4 * rank:4 * rank + 4])      # ... of which each takes 4 windows
        most = max(most, (a - b).abs().max().item())
        with torch.no_grad():
            alone.table -= 10 * a
            both.module.table -= 10 * b
    gap = (alone.table - both.module.table).abs().max().item()
    copies = [torch.zeros_like(both.module.table) for _ in range(ranks)]
    dist.all_gather(copies, both.module.table.detach())
    if rank == 0:
        print(f'{str(dtype):14s} 300 steps: largest difference of a slope {most:.1e}, of the final table {gap:.1e}; the two copies are equal: {torch.equal(*copies)}', flush=True)
    assert torch.equal(*copies) and most < (1e-14 if dtype is torch.float64 else 1e-5)
dist.destroy_process_group()
