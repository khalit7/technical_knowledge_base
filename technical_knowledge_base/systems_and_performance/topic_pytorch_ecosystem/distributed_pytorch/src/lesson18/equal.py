"""Measured for sections 5 and 6: train_ddp.py's loop on two ranks beside lesson 5's loop in one process, same seed, 1,000 steps of AdamW. Prints JSON on rank 0."""
import json, sys
import torch, torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
from alice import TableModel, batch, loss_of
torch.set_num_threads(2)
dist.init_process_group('gloo'); rank, n = dist.get_rank(), dist.get_world_size(); share = 8 // n
def new(): m = TableModel(); return m, torch.optim.AdamW(m.parameters(), lr=0.03, weight_decay=0.0), torch.Generator().manual_seed(0)
(alone, o1, g1), (m, o2, g2) = new(), new(); ddp = DDP(m); worst = 0.; gaps = []; copies = []
for step in range(1000):
    x, y = batch(g1); a = loss_of(alone, x, y); a.backward(); sa = alone.table.grad.clone(); o1.step(); o1.zero_grad()
    x, y = batch(g2); k = slice(rank * share, (rank + 1) * share); b = loss_of(ddp, x[k], y[k]); b.backward(); sb = m.table.grad.clone(); o2.step(); o2.zero_grad()
    if step == 0: first = (sa - sb).abs().max().item()
    mean = b.detach().clone(); dist.all_reduce(mean); gaps.append(abs(mean.item() / n - a.item()))
    both = [torch.zeros_like(m.table) for _ in range(n)]; dist.all_gather(both, m.table.detach()); copies.append(all(torch.equal(both[0], c) for c in both))
if rank == 0: print(json.dumps({'ranks': n, 'steps': 1000, 'copies equal to the last bit after how many steps': sum(copies), 'largest gap of the mean loss to one process': max(gaps), 'largest gap of the table': (alone.table - m.table).abs().max().item(), 'slope gap, step 0': first, 'last loss alone': a.item(), 'last mean loss': mean.item() / n}))
dist.destroy_process_group()
