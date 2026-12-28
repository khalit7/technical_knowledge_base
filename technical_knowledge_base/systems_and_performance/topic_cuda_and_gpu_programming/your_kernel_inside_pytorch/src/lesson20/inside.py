"""What one launch costs the processor inside the compiled training step: the calls are timed where the generated code makes them. Also the names of all kernels that differ between the two compiled models."""
import collections, gc, random, statistics, time, torch, mine
from page import batch, loss_of, optimiser_for
from small import small_gpt, with_our_softmax, with_pytorch
from torch.profiler import profile, ProfilerActivity
x, y = [t.cuda() for t in batch(0)]; M = {}; S = collections.defaultdict(list)
for n, mix in (('PyTorch', with_pytorch), ('ours', with_our_softmax)): m = small_gpt(mix); M[n] = (torch.compile(m), optimiser_for(m))
def step(n): m, o = M[n]; loss_of(m, x, y).backward(); o.step(); o.zero_grad()
for _ in range(30):
    for n in M: step(n)
T = {n: [] for n in M}; order = list(M)                 # first the whole step, unwrapped, the models in random order
for _ in range(301):
    random.shuffle(order)
    for n in order: torch.cuda.synchronize(); a = time.perf_counter(); step(n); torch.cuda.synchronize(); T[n].append((time.perf_counter() - a) * 1e6)
print('step |', ' | '.join(f'{n} {statistics.median(t):.0f} us' for n, t in T.items()))
def timed(name, f):
    def g(*a, **k): t = time.perf_counter(); r = f(*a, **k); S[name].append((time.perf_counter() - t) * 1e6); return r
    return g
seen = set()
for o in gc.get_objects():
    if type(o) is dict:
        for k, v in list(o.items()):
            if isinstance(k, str) and k.startswith('triton_per_fused__softmax') and hasattr(v, 'run') and id(v) not in seen: seen.add(id(v)); v.run = timed(k, v.run)
for nm in ('softmax', 'softmax_back'): op = getattr(torch.ops.mine, nm).default; op._op = timed('mine.' + nm, op._op)
for _ in range(150):
    for n in M: torch.cuda.synchronize(); step(n)
for k, v in S.items(): print(f'processor | {k[:70]} | {len(v) / 150:.0f} in a step | {statistics.median(v):.1f} us each')
# the profiler comes last: it makes every later launch dearer
C = {}
for n in M:
    with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as p: step(n); torch.cuda.synchronize()
    C[n] = collections.Counter(e.name.split('(')[0][:120] for e in p.events() if e.device_type.name == 'CUDA' and 'aten::' not in e.name and 'Sync' not in e.name)
for k in sorted(set(C['PyTorch']) | set(C['ours'])):
    if 'softmax' in k or 'joined' in k: print(f"kernel | PyTorch {C['PyTorch'][k]} | ours {C['ours'][k]} | {k}")
