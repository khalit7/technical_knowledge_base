"""Section 7: ways to part, one per start. usage: torchrun --standalone --nproc-per-node 2 hangs.py <case>   (or two plain python processes with RANK, WORLD_SIZE, MASTER_ADDR, MASTER_PORT)
Card 0 brings 1, 2, 3 and so on, card 1 twice as much, so a right sum is 3, 6, 9 and so on, and a sum of the wrong pair shows (up to 5,592,405 numbers: 3 i stays below 2 ** 24). The time limit is 8 seconds."""
import os, signal, sys, time
from datetime import timedelta
import torch, torch.distributed as dist
rank, case = int(os.environ['RANK']), sys.argv[1]; torch.cuda.set_device(rank); t0 = time.time()
say = lambda *a: os.write(1, (f'{case} | card {rank} | {time.time() - t0:.1f} s | ' + ' '.join(map(str, a)) + '\n').encode())
dist.init_process_group('nccl', timeout=timedelta(seconds=8)); w = torch.ones(1, device='cuda'); dist.all_reduce(w); torch.cuda.synchronize(); t0 = time.time()
def go(*sizes, call=dist.all_reduce, t=torch.float32):
    X = [torch.arange(1, n + 1, device='cuda', dtype=t) * (1 + rank) for n in sizes]
    for x in X: call(x)
    say('calls came back'); torch.cuda.synchronize(); say('waited for the card'); return X
def count(X):                                                         # 1 right, 0 no number, 2 some other sum: how many of each, one stretch after the other
    for x in X:
        want = 3 * torch.arange(1, len(x) + 1, device='cuda', dtype=x.dtype); v, k = torch.unique_consecutive(torch.where(x == want, 1, torch.where(x == 0, 0, 2)), return_counts=True)
        say('map:', ' '.join(f'{a}x{b}' for a, b in list(zip(v.tolist(), k.tolist()))[:24])); bad = (x != want).nonzero()[:1]
        if len(bad): p = bad[-1].item(); q = min(len(x) - 1, p + 4); say(f'place {q + 1}: {x[q].item():.0f}, should be {want[q].item():.0f}')
    say('right:', ', '.join(f'{(x == 3 * torch.arange(1, len(x) + 1, device="cuda", dtype=x.dtype)).sum().item()} of {len(x)}' for x in X))
try:
    if case == 'right': count(go(1000))
    if case == 'one_more': count(go(1000 + rank))
    if case == 'thousand_more': count(go(1000000 + 1000 * rank))
    if case == 'border': count(go(2096652 + 1000 * rank))                 # the longer list needs one more round of NCCL's ring
    if case == 'order': count(go(*((1000, 2000) if rank else (2000, 1000))))
    if case == 'order_large': count(go(*((1000, 1000000) if rank else (1000000, 1000))))
    if case == 'other_call': count(go(1000, call=dist.all_reduce if rank == 0 else (lambda x: dist.broadcast(x, src=0))))
    if case == 'other_type':
        count(go(1000, t=torch.float32 if rank == 0 else torch.float64))
    if case == 'one_and_thousand': count(go(1 if rank == 0 else 1000))
    if case == 'skipped':
        if rank == 0: count(go(1000))
        else: time.sleep(12); say('did something else')
    if case == 'dead':
        if rank == 1: say('dies'); os.kill(os.getpid(), signal.SIGKILL)
        time.sleep(.5); count(go(1000))
except Exception as e: say('ERROR', type(e).__name__, str(e).split('\n')[0][:200])
say('goes on'); time.sleep(2); say('still here')
