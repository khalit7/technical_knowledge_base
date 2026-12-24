"""Measured for sections 5 and 6: the small GPT under DDP on two ranks. The order in which slopes become ready and buckets leave (a hook on every parameter, a
communication hook that notes the bucket and then does what DDP does without one), the calls of a step, and the calls of 4 pieces with and without no_sync.
Bucket events come from the communication hook; the counts from PyTorch's flight recorder, without that hook. Prints JSON on rank 0."""
import contextlib, json
import torch, torch.distributed as dist
import torch._C._distributed_c10d as c10d
from torch.nn.parallel import DistributedDataParallel as DDP
from model import GPTConfig, make_model, get_batch
torch.set_num_threads(1)
dist.init_process_group('gloo'); rank, n = dist.get_rank(), dist.get_world_size()
def seen():
    d = json.loads(c10d._dump_fr_trace_json(True, False)); return [(e['profiling_name'].split(':')[-1], e['input_sizes']) for e in d.get('entries', [])]
def step(ddp, s, ctx=contextlib.nullcontext): 
    x, y = get_batch(cfg, step=s); k = slice(rank * 4, rank * 4 + 4)
    with ctx(): ddp(x[k], y[k])[1].backward()
cfg = GPTConfig(); out = {}
a = len(seen()); model = make_model(cfg); ddp = DDP(model); out['calls at the start'] = seen()[a:]; per = []
for s in range(3):
    a = len(seen()); step(ddp, s); per.append(seen()[a:]); model.zero_grad()
out['calls of the first three steps'] = per
def four(use):
    a = len(seen())
    for i in range(4): step(ddp, 3 + i, ddp.no_sync if use and i < 3 else contextlib.nullcontext)
    g = [p.grad.clone() for p in model.parameters()]; model.zero_grad(); return seen()[a:], g
(c1, g1), (c2, g2) = four(False), four(True)
out['4 pieces, no_sync off'], out['4 pieces, no_sync for 3'] = c1, c2; out['largest difference of a slope'] = max((p - q).abs().max().item() for p, q in zip(g1, g2)); out['largest slope'] = max(p.abs().max().item() for p in g1)
log = []; ddp2 = DDP(m2 := make_model(cfg)); size = {}
for name, p in m2.named_parameters(): p.register_post_accumulate_grad_hook(lambda p, name=name: log.append(['ready', name, p.numel() * 4]))
def note(state, bucket):
    log.append(['sent', bucket.index(), bucket.buffer().numel() * 4, len(bucket.parameters())]); f = dist.all_reduce(bucket.buffer().div_(n), async_op=True).get_future(); return f.then(lambda q: q.value()[0])
ddp2.register_comm_hook(None, note)
steps = []
for s in range(2): log.clear(); step(ddp2, s); steps.append(list(log)); m2.zero_grad()
out['events of step 0'], out['events of step 1'] = steps; out['parameters'] = len(list(model.parameters())); out['ranks'] = n
if rank == 0: print(json.dumps(out))
dist.destroy_process_group()
