"""Section 8: is the step faster on two cards? Run once on both cards, 2026-12-24 (speed.json). It needs both, and only the lead starts it. From src/lesson18:

    sh speed.sh OWNER    both cards, under a minute. OWNER is the name under which the caller holds BOTH locks, "bench" and "gpu1"; speed.sh stops
                         before anything starts if a lock has another owner or a process is on a card. Writes speed.json, which build_data.py puts into the page
    sh speed.sh dry      the same code on the CPU with gloo and tiny sizes, cards hidden: only a test of the script, writes nothing

For the small GPT and a wider one, times one training step (forward, backward, AdamW; float32, eager) three ways: one card with B windows (the other card waits), two cards with B
each, two cards with B/2 each. Beside them, on two cards with B each: the step without the exchange (no_sync) and the exchange alone (all-reduces of as many bytes, in buckets).
Each time is the median of 20 steps after 10 warm-up steps; the clock stops after the card has finished; of two cards the slower one counts."""
import json, os, statistics, sys, time
name = sys.argv[1]
dry = name == 'dry'
rank = int(os.environ['LOCAL_RANK'])
import torch, torch.distributed as dist
from datetime import timedelta
from torch.nn.parallel import DistributedDataParallel as DDP
from model import GPT, GPTConfig
device = 'cpu' if dry else f'cuda:{rank}'
if dry: torch.set_num_threads(1); dist.init_process_group('gloo', timeout=timedelta(seconds=60))
else: torch.cuda.set_device(rank); dist.init_process_group('nccl', timeout=timedelta(seconds=60), device_id=torch.device(device))
wait = (lambda: None) if dry else torch.cuda.synchronize
REPEATS, WARM = (3, 1) if dry else (20, 10)


def clock(fn):
    for _ in range(WARM): fn()
    out = []
    for _ in range(REPEATS): wait(); t = time.perf_counter(); fn(); wait(); out.append(1e3 * (time.perf_counter() - t))
    return statistics.median(out)


def slower(ms): t = torch.tensor([ms], device=device); dist.all_reduce(t, op=dist.ReduceOp.MAX); return t.item()


def stepper(net, opt, B, T, V, ctx=None):
    x, y = (torch.randint(V, (B, T), device=device) for _ in 'xy')
    def step():
        if ctx:
            with ctx(): net(x, y)[1].backward()
        else: net(x, y)[1].backward()
        opt.step(); opt.zero_grad()
    return step


def case(label, width, layers, T, B):
    cfg = GPTConfig(d_model=width, n_layer=layers, block_size=T); torch.manual_seed(0); model = GPT(cfg).to(device); new = lambda: torch.optim.AdamW(model.parameters(), lr=1e-4)
    n = sum(p.numel() for p in model.parameters()); r = {'model': label, 'width': width, 'layers': layers, 'window': T, 'parameters': n, 'bytes of slopes': 4 * n, 'B': B}
    dist.barrier(); r['one card, B'] = clock(stepper(model, new(), B, T, cfg.vocab_size)) if rank == 0 else 0.; dist.barrier()
    ddp = DDP(model, device_ids=None if dry else [rank]); opt = new()
    r['two cards, B each'] = slower(clock(stepper(ddp, opt, B, T, cfg.vocab_size))); r['two cards, B/2 each'] = slower(clock(stepper(ddp, opt, B // 2, T, cfg.vocab_size)))
    r['two cards, B each, no exchange'] = slower(clock(stepper(ddp, opt, B, T, cfg.vocab_size, ddp.no_sync)))
    sizes, cap, now = [], dist._DEFAULT_FIRST_BUCKET_BYTES, 0
    for p in reversed(list(model.parameters())):          # about DDP's own buckets
        now += 4 * p.numel()
        if now >= cap: sizes.append(now); now, cap = 0, 25 * 2 ** 20
    if now: sizes.append(now)
    pieces = [torch.zeros(s // 4, device=device) for s in sizes]; r['buckets, about'] = len(sizes)
    r['the exchange alone'] = slower(clock(lambda: [dist.all_reduce(p) for p in pieces])); del model, ddp, opt, pieces
    if not dry: torch.cuda.empty_cache()
    return r


out = [case('small GPT', 64, 2, 16, 4), case('wider GPT', 128, 2, 16, 4)] if dry else [case('small GPT', 256, 4, 64, 64), case('wider GPT', 1024, 8, 256, 32)]
if rank == 0:
    for r in out: print(json.dumps(r), flush=True)
    if not dry: json.dump({'torch': torch.__version__, 'card': torch.cuda.get_device_name(0), 'repeats': REPEATS, 'cases': out}, open('speed.json', 'w'), indent=1)
dist.barrier(); dist.destroy_process_group()
