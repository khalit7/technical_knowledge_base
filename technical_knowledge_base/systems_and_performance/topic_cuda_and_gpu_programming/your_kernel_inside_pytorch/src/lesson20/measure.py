"""Lesson 20: times. One program start prints one set; run.sh starts it three times.
steps: one training step of the small GPT from call to end (stopwatch with a wait before each look), the models in a new random order each round; alone: the operators on the large case and at the GPT's size, two events."""
import faulthandler, math, random, statistics, sys, time, torch
import mine
from build import load_mine
from page import batch, loss_of, optimiser_for
from small import later, small_gpt, with_our_softmax, with_pytorch, with_the_library
from torch.profiler import profile, ProfilerActivity
load_mine('fast', 'rule.cu'); torch.library.register_fake('fast::softmax')(lambda x, f: torch.empty_like(x)); torch.library.register_fake('fast::softmax_back')(lambda g, p, f: torch.empty_like(p))
load_mine('visible', 'visible.cu')
faulthandler.dump_traceback_later(80, exit=True)
def with_rule_in_cpp(q, k, v): return torch.ops.fast.softmax(q @ k.transpose(2, 3), 0.125) @ v
WAYS = {'PyTorch': with_pytorch, 'ours': with_our_softmax, 'ours, rule in C++': with_rule_in_cpp, 'one call': with_the_library}
def kernels(go):
    with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as p: go(); torch.cuda.synchronize()
    return [e for e in p.events() if e.device_type.name == 'CUDA' and 'aten::' not in e.name and 'Sync' not in e.name]
x, y = [t.cuda() for t in batch(0)]
def steps(compiled):
    M = {}
    for name, mix in WAYS.items():
        m = small_gpt(mix); o = optimiser_for(m); M[name] = (torch.compile(m) if compiled else m, o)
    def step(name): m, o = M[name]; loss = loss_of(m, x, y); loss.backward(); o.step(); o.zero_grad()
    for _ in range(60):
        for n in M: step(n)
    T = {n: [] for n in M}; names = list(M); random.seed(len(names) + compiled + int(time.time()))          # the models in a new order in every round
    def clocks(n):
        m, o = M[n]; a = time.perf_counter(); loss = loss_of(m, x, y); b = time.perf_counter(); loss.backward(); c = time.perf_counter(); o.step(); o.zero_grad(); return b - a, c - b
    for _ in range(301):
        random.shuffle(names)
        for n in names: torch.cuda.synchronize(); a = time.perf_counter(); f, b = clocks(n); torch.cuda.synchronize(); T[n].append((time.perf_counter() - a, f, b))
    for n in M:
        k = kernels(lambda: step(n)); real = [e for e in k if not e.name.startswith(('Memset', 'Memcpy'))]; t, f, b = [statistics.median(v) * 1e6 for v in zip(*T[n])]
        print(f"step | {'compiled' if compiled else 'plain'} | {n} | {t:.0f} us | processor {f:.0f} forward {b:.0f} back | {len(k)} orders | {len(real)} kernels | {sum(e.device_time for e in k):.0f} us of work")
def events(go, warm):
    for _ in range(warm): go()
    t = []
    for _ in range(21): a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True); a.record(); go(); b.record(); b.synchronize(); t.append(a.elapsed_time(b) * 1000)
    return statistics.median(t)
def alone(rows, count):
    s = ((torch.arange(rows * 64, device='cuda') * 7 % 23) - 11).float().view(-1, 64, 64).requires_grad_(); g = ((torch.arange(rows * 64, device='cuda') * 5 % 13) - 6).float().view(-1, 64, 64)
    lines = lambda: (s * 0.125).masked_fill(later, -math.inf).softmax(-1)
    for n, f in (('PyTorch', lines), ('ours', lambda: mine.softmax(s, 0.125))):
        p = f(); back = lambda: torch.autograd.grad(p, s, g, retain_graph=True)
        if count: a, b = kernels(f), kernels(back); real = lambda q: sum(not e.name.startswith(('Memset', 'Memcpy')) for e in q); print(f'count | {rows} rows | {n} | forward {len(a)} orders, {real(a)} kernels | back {len(b)} orders, {real(b)} kernels', flush=True); continue
        print(f'alone | {rows} rows | {n} | forward {events(f, 100):.2f} us | back {events(back, 100):.2f} us', flush=True)
        if n == 'ours': p = p.detach(); f8 = torch.ops.visible.back; far = (f8(g, p, 0.125) - mine.softmax_back(g, p, 0.125)).abs().max(); print(f'direct | {rows} rows | back, hidden places unread {events(lambda: f8(g, p, 0.125), 100):.2f} us | as in mine.cu {events(lambda: mine.softmax_back(g, p, 0.125), 100):.2f} us | largest difference {far:.1e}')
        del p
for w in sys.argv[1:]:
    if w == 'alone': alone(2048, False); alone(2097152, False); alone(2048, True)          # the profiler last: it makes every later launch dearer
    else: steps(w == 'compiled')
