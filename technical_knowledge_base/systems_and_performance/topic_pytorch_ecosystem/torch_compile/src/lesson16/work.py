"""work.py: the small GPT, 8 windows, on the card, three ways: eager; the list without a compiler (backend="eager"); compiled.
The processor's clock for forward and backward (no wait between start and stop; the card is idle at the start), in turns, five rounds of 50; and what the profiler counts in one step: operations that pass through PyTorch (events aten::*, nested ones included), kernels launched, median time of one launch; Python function calls (cProfile). One JSON line."""
import cProfile, json, os, pstats, random, statistics as S, time, torch
from torch.profiler import ProfilerActivity as A, profile
from model import GPTConfig, get_batch, make_model
from timing import wait
torch.set_num_threads(4); c = GPTConfig(); x, y = get_batch(c, 0, 'cuda'); V = {}
for n in ('eager', 'list only', 'compiled'):
    m = make_model(c, 'cuda'); f = m if n == 'eager' else torch.compile(m, backend='eager') if n == 'list only' else torch.compile(m); V[n] = (m, f)
    for _ in range(4): f(x, y)[1].backward(); m.zero_grad()
T = {n: ([], [], []) for n in V}; R = {'load': round(os.getloadavg()[0], 1)}; ms = lambda a, b: 1e3 * (b - a)
for r in range(6):
    o = list(V); random.Random(r).shuffle(o)
    for n in o:
        m, f = V[n]
        for i in range(70):
            wait(); a = time.perf_counter(); l = f(x, y)[1]; b = time.perf_counter(); l.backward(); d = time.perf_counter(); wait(); e = time.perf_counter(); m.zero_grad()
            if i >= 20 and r: [q.append(v) for q, v in zip(T[n], (ms(a, b), ms(b, d), ms(a, e)))]
for n, (m, f) in V.items():
    with profile(activities=[A.CPU, A.CUDA]) as p: f(x, y)[1].backward(); wait()
    m.zero_grad(); ev = p.profiler.kineto_results.events(); L = [e.duration_ns() / 1e3 for e in ev if 'LaunchKernel' in e.name()]
    pr = cProfile.Profile(); pr.enable(); l = f(x, y)[1]; pr.disable(); m.zero_grad()
    R[n] = {'forward': S.median(T[n][0]), 'backward': S.median(T[n][1]), 'card done': S.median(T[n][2]), 'operations': sum(e.name().startswith('aten::') for e in ev), 'launches': len(L), 'us a launch': S.median(L), 'Python calls forward': pstats.Stats(pr).total_calls}
print('JSON ' + json.dumps(R))
