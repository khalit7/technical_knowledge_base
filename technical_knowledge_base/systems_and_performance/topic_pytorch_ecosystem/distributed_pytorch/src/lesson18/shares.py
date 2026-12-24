"""Measured for sections 3 and 8. Unequal shares under DDP: rank 0 has 3 places, rank 1 has 1; with and without the repair. And the buckets of section 8's wider GPT (8 layers, 1,024 numbers a place). Prints JSON on rank 0."""
import json
import torch, torch.distributed as dist, torch.nn.functional as F
import torch._C._distributed_c10d as c10d
from torch.nn.parallel import DistributedDataParallel as DDP
from alice import TableModel
from model import GPT, GPTConfig
torch.set_num_threads(1); dist.init_process_group('gloo'); rank, n = dist.get_rank(), dist.get_world_size(); out = {}
x, y = torch.tensor([1, 1, 2, 1]), torch.tensor([2, 3, 4, 5]); mine = slice(0, 3) if rank == 0 else slice(3, 4)
whole = TableModel(); F.cross_entropy(whole.table[x], y).backward(); whole = whole.table.grad
class Row(torch.nn.Module):
    def __init__(self): super().__init__(); self.table = TableModel().table
    def forward(self, x): return self.table[x]
for repair in (False, True):
    m = Row(); d = DDP(m); loss = F.cross_entropy(d(x[mine]), y[mine])
    if repair: count = torch.tensor(float(len(x[mine]))); total = count.clone(); dist.all_reduce(total); loss = loss * count * n / total
    loss.backward(); out['unequal shares, slopes off by, ' + ('repaired' if repair else 'as it is')] = (m.table.grad - whole).abs().max().item()
def seen(): return [e['input_sizes'][0][0] for e in json.loads(c10d._dump_fr_trace_json(True, False)).get('entries', []) if e['profiling_name'].endswith('all_reduce') and e['input_sizes'][0]]
for name, c in (('small GPT', GPTConfig()), ('wider GPT', GPTConfig(d_model=1024, n_layer=8, block_size=256))):
    m = GPT(c); d = DDP(m)
    for s in range(3): a = len(seen()); d(torch.zeros(1, 8, dtype=torch.long), torch.zeros(1, 8, dtype=torch.long))[1].backward(); m.zero_grad()
    out['buckets, ' + name] = [4 * k for k in seen()[a:]]; del m, d
if rank == 0: print(json.dumps(out))
dist.destroy_process_group()
