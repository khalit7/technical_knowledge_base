"""Time and memory of a step on two cards: DDP against FSDP2. RUN ONCE on two cards, by the lead, 2026-12-24 (speed.json). It needs both cards; every further run needs a new approval. From src/lesson19:

    sh speed.sh OWNER    both cards, about a minute. OWNER is the name under which the caller holds BOTH locks, "bench" and "gpu1". Writes speed.json
    sh speed.sh dry      the same code on the CPU with gloo and tiny sizes, cards hidden: only a test of the script, writes nothing

The small GPT and lesson 18's wider one (1,024 numbers for each place, 8 blocks, 256 characters, 404 MB), the same share on each card, float32, eager. Ways: DDP; FSDP2 with a piece for
each block; the same with bfloat16 parameters; FSDP2 as one piece. Each time is the median of 20 steps after 10 warm-up steps, the clock stops after the card has finished, the
slower card counts. Memory: allocated between steps, and the highest moment of a step."""
import gc, json, os, statistics, sys, time
name = sys.argv[1]; dry = name == 'dry'; rank = int(os.environ['LOCAL_RANK'])
import torch, torch.distributed as dist
from datetime import timedelta
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import MixedPrecisionPolicy, fully_shard
from torch.nn.parallel import DistributedDataParallel as DDP
from model import GPT, GPTConfig
kind = 'cpu' if dry else 'cuda'; device = 'cpu' if dry else f'cuda:{rank}'
if dry: torch.set_num_threads(1); dist.init_process_group('gloo', timeout=timedelta(seconds=60))
else: torch.cuda.set_device(rank); dist.init_process_group('nccl', timeout=timedelta(seconds=60), device_id=torch.device(device))
wait = (lambda: None) if dry else torch.cuda.synchronize
REPEATS, WARM = (3, 1) if dry else (20, 10); mesh = init_device_mesh(kind, (2,))


def slower(v): t = torch.tensor([float(v)], device=device); dist.all_reduce(t, op=dist.ReduceOp.MAX); return t.item()


def case(label, how, width, layers, T, B):
    start = 0 if dry else torch.cuda.memory_allocated()          # what the case before left behind: should be about 0
    torch.manual_seed(0); cfg = GPTConfig(d_model=width, n_layer=layers, block_size=T); model = GPT(cfg)      # built on the processor
    if how == 'DDP': net = DDP(model.to(device), device_ids=None if dry else [rank])
    else:
        k = {'mp_policy': MixedPrecisionPolicy(param_dtype=torch.bfloat16)} if 'bfloat16' in how else {}
        if 'one piece' not in how: [fully_shard(b, mesh=mesh, **k) for b in model.blocks]
        net = fully_shard(model, mesh=mesh, **k)
    opt = torch.optim.AdamW(net.parameters(), lr=1e-4); x, y = (torch.randint(cfg.vocab_size, (B, T), device=device) for _ in 'xy')
    def step(): net(x, y)[1].backward(); opt.step(); opt.zero_grad()
    for _ in range(WARM): step()
    wait(); rest = 0 if dry else torch.cuda.memory_allocated(); times = []
    if not dry: torch.cuda.reset_peak_memory_stats()
    for _ in range(REPEATS): dist.barrier(); wait(); t = time.perf_counter(); step(); wait(); times.append(1e3 * (time.perf_counter() - t))
    r = {'model': label, 'how': how, 'width': width, 'layers': layers, 'window': T, 'B on each card': B, 'ms': slower(statistics.median(times)), 'at the start': slower(start), 'between steps': slower(rest), 'highest': slower(0 if dry else torch.cuda.max_memory_allocated())}
    del model, net, opt, step, x, y; gc.collect()
    if not dry: torch.cuda.empty_cache()
    return r


SIZES = [('small GPT', 64, 2, 16, 4)] if dry else [('small GPT', 256, 4, 64, 64), ('wider GPT', 1024, 8, 256, 32)]
out = [case(s[0], how, *s[1:]) for s in SIZES for how in ('DDP', 'FSDP2', 'FSDP2, bfloat16', 'FSDP2, one piece')]
if rank == 0:
    for r in out: print(json.dumps(r), flush=True)
    if not dry: json.dump({'torch': torch.__version__, 'card': torch.cuda.get_device_name(0), 'repeats': REPEATS, 'cases': out}, open('speed.json', 'w'), indent=1)
dist.barrier(); dist.destroy_process_group()
