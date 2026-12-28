"""Section 5: one training step of the wider GPT (PyTorch lesson 18's: width 1,024, 8 layers) and of the small GPT on two cards. Medians of 20 steps with and without the exchange, then one step seen by PyTorch's profiler on card 0.
usage: PYTHONPATH=<the PyTorch course's src/model> torchrun --standalone --nproc-per-node 2 ddp_step.py <folder for the trace>"""
import json, os, statistics, sys, time
import torch, torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
from torch.profiler import profile, ProfilerActivity
from model import GPT, GPTConfig
rank = int(os.environ['RANK']); torch.cuda.set_device(rank); dist.init_process_group('nccl', device_id=torch.device('cuda', rank))
def both(v): t = torch.zeros(2, device='cuda', dtype=torch.float64); t[rank] = v; dist.all_reduce(t); return t.tolist()      # the values of card 0 and of card 1
def med(f, k=20, warm=10):
    for _ in range(warm): f()
    out = []
    for _ in range(k): torch.cuda.synchronize(); t = time.perf_counter(); f(); torch.cuda.synchronize(); out.append(1e3 * (time.perf_counter() - t))
    return both(statistics.median(out))
for name, cfg, B in (('small', GPTConfig(d_model=256, n_layer=4, block_size=64), 64), ('wider', GPTConfig(d_model=1024, n_layer=8, block_size=256), 32)):
    torch.manual_seed(0); net = GPT(cfg).cuda(); ddp = DDP(net, device_ids=[rank]); opt = torch.optim.AdamW(ddp.parameters(), lr=1e-4); x, y = (torch.randint(cfg.vocab_size, (B, cfg.block_size), device='cuda') for _ in 'xy')
    def step(): ddp(x, y)[1].backward(); opt.step(); opt.zero_grad()
    def alone():
        with ddp.no_sync(): step()
    n = sum(p.numel() for p in net.parameters()); slopes = torch.zeros(n, device='cuda'); a = med(alone); w = med(step); e = med(lambda: dist.all_reduce(slopes)); del slopes
    if rank == 0: print(f'{name} | {n} | ' + ' | '.join(f'{v[0]:.2f} | {v[1]:.2f}' for v in (a, w, e)), flush=True)      # numbers, then for card 0 and card 1: without the exchange, with it, one all-reduce of all slopes, ms
    for _ in range(3): step()
    torch.cuda.synchronize()
    with profile(activities=[ProfilerActivity.CUDA, ProfilerActivity.CPU]) as p: step(); torch.cuda.synchronize()
    f = f'{sys.argv[1]}/{name}{rank}.json'; p.export_chrome_trace(f); J = json.load(open(f)); E = J['traceEvents']; own = [q for q in E if q.get('cat') == 'kernel' and 'nccl' not in q['name'].lower()]; nc = [q for q in E if q.get('cat') == 'kernel' and 'nccl' in q['name'].lower()]
    at = lambda q: float(q['ts']) + float(q['dur']) + float(J.get('baseTimeNanoseconds', 0)) / 1e3; last = at(max((q for q in own if float(q['ts']) < float(nc[-1]['ts'])), key=at)); t = both(last), both(at(nc[-1]))
    if rank == 0: print(f'{name} ends | card 1 has its last slope {(t[0][1] - t[0][0]) / 1e3:.2f} ms after card 0 | NCCL ends on card 0 {(t[1][0] - t[0][0]) / 1e3:.2f} and on card 1 {(t[1][1] - t[0][0]) / 1e3:.2f} ms after card 0 had its last slope', flush=True)
    if rank == 0:
        K = sorted((float(q['ts']), float(q['dur']), q['args'].get('stream'), q['name'], q['args'].get('grid'), q['args'].get('block')) for q in E if q.get('cat') == 'kernel'); t0 = K[0][0]
        out = {'nccl': [[round(t - t0, 1), round(t - t0 + d, 1), s, nm, g, b] for t, d, s, nm, g, b in K if 'nccl' in nm.lower() or s != K[0][2]], 'own': []}
        for t, d, s, nm, g, b in K:
            if 'nccl' in nm.lower() or s != K[0][2]: continue
            a0, a1 = t - t0, t - t0 + d
            if out['own'] and a0 - out['own'][-1][1] < 20: out['own'][-1][1] = round(a1, 1); out['own'][-1][2] += 1; out['own'][-1][3] = round(out['own'][-1][3] + d, 1)
            else: out['own'].append([round(a0, 1), round(a1, 1), 1, round(d, 1)])
        print(name, 'trace', json.dumps(out), flush=True)
    del ddp, net, opt; torch.cuda.empty_cache()
dist.destroy_process_group()
