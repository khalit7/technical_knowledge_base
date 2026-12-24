"""Measured for sections 4 to 6: a weight changed by hand on one rank, an optimiser whose memory is loaded on one rank only, a sampler with drop_last. Prints JSON on rank 0."""
import json
import torch, torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
from torch.utils.data import DistributedSampler
from alice import TableModel, batch, loss_of
dist.init_process_group('gloo'); rank, n = dist.get_rank(), dist.get_world_size(); torch.set_num_threads(1); torch.use_deterministic_algorithms(True)
def same(t): c = [torch.zeros_like(t) for _ in range(n)]; dist.all_gather(c, t.detach().contiguous()); return all(torch.equal(c[0], q) for q in c)
def new(): model = TableModel(); return model, DDP(model), torch.optim.AdamW(model.parameters(), lr=0.03, weight_decay=0.0), torch.Generator().manual_seed(0)
def train(model, ddp, opt, gen, steps):
    for _ in range(steps): x, y = batch(gen); k = slice(8 // n * rank, 8 // n * (rank + 1)); loss_of(ddp, x[k], y[k]).backward(); opt.step(); opt.zero_grad()
out = {}; a = new(); train(*a, 20); out['after 20 steps'] = same(a[0].table); weights, memory = a[0].state_dict(), a[2].state_dict()
for who, ranks in (('every rank', range(n)), ('rank 0 only', [0])):          # go on from a file: the optimiser's memory loaded on ... ranks
    b = new(); b[0].load_state_dict(weights)
    if rank in ranks: b[2].load_state_dict(memory)
    train(*b, 20); out['optimiser loaded on ' + who] = same(b[0].table)
if rank == 1:
    with torch.no_grad(): a[0].table[0, 0] += 1
train(*a, 20); out['a weight changed by hand on rank 1'] = same(a[0].table)
out['10 items, 4 ranks'] = {str(d): [len(DistributedSampler(range(10), num_replicas=4, rank=r, drop_last=d)) for r in range(4)] for d in (False, True)}
if rank == 0: print(json.dumps(out))
dist.destroy_process_group()
