"""Measured for sections 4 and 5: what happens when a script gets one thing wrong. Lesson 5's table model, 1,000 steps, two ranks. Prints JSON on rank 0."""
import json
import torch, torch.distributed as dist
from torch.distributed.constants import default_pg_timeout, default_pg_nccl_timeout
from torch.nn.parallel import DistributedDataParallel as DDP
from alice import TableModel, batch, loss_of
from evaluate import evaluate
torch.set_num_threads(1); torch.use_deterministic_algorithms(True)
dist.init_process_group('gloo'); rank, n = dist.get_rank(), dist.get_world_size()
def same(t): c = [torch.zeros_like(t) for _ in range(n)]; dist.all_gather(c, t.detach().contiguous()); return torch.equal(*c)
def run(part, wrapped=True, call_wrapper=True, steps=1000):
    model = TableModel(); net = DDP(model) if wrapped else model; opt = torch.optim.AdamW(model.parameters(), lr=0.03, weight_decay=0.0); gen = torch.Generator().manual_seed(0); eq = None
    for _ in range(steps):
        x, y = batch(gen); loss = loss_of(net if call_wrapper else model, x[part], y[part]); loss.backward()
        if eq is None: eq = same(model.table.grad)
        opt.step(); opt.zero_grad()
    return model, {'last loss': loss.item(), 'validation': evaluate(model), 'slopes equal after step 1': eq, 'copies equal at the end': same(model.table)}
own = slice(4 * rank, 4 * rank + 4); first = slice(0, 4); out = {}
_, out['each its own part'] = run(own)
forgot, out['both the same part'] = run(first); alone, a = run(first, wrapped=False); out['both the same part, equal to one process with 4 windows'] = torch.equal(forgot.table, alone.table)
_, out['model called instead of ddp'] = run(own, call_wrapper=False)
out['names, model'] = list(TableModel().state_dict()); out['names, ddp'] = list(DDP(TableModel()).state_dict()); out['timeouts, minutes'] = [default_pg_timeout.total_seconds() / 60, default_pg_nccl_timeout.total_seconds() / 60]
import torch.nn.parallel.distributed as D; out['bucket caps, bytes'] = [dist._DEFAULT_FIRST_BUCKET_BYTES, D._DEFAULT_BUCKET_CAP_MB * 2 ** 20]; out['torch'] = torch.__version__
every = [None] * n; dist.all_gather_object(every, out)
if rank == 0: print(json.dumps(every))
dist.destroy_process_group()
