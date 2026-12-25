"""both_clocks.py: the small GPT, 8 windows, eager and compiled in turns in one process, whole steps, by two clocks:
'each step': wait, clock, step, wait, clock (as in puzzle.py), median and mean; 'whole block': the clock is read only before and after 200 steps, no wait between (as in steady.py). Nine rounds, first two not counted. One JSON line, ms for a step."""
import json, os, random, statistics as S, time, torch
from model import GPTConfig, get_batch, make_model
from timing import wait
torch.set_num_threads(4); cfg = GPTConfig(); data = [get_batch(cfg, i, 'cuda') for i in range(20)]; V = {}
for n in ('eager', 'compiled'):
    m = make_model(cfg, 'cuda'); o = torch.optim.AdamW(m.parameters(), lr=6e-4); V[n] = (torch.compile(m) if n == 'compiled' else m, o)
def step(f, o, i):
    x, y = data[i % 20]; l = f(x, y)[1]; l.backward(); o.step(); o.zero_grad(); return l.detach()
R = {n: {'each step, median': [], 'each step, mean': [], 'whole block': []} for n in V}; R['load'] = os.getloadavg()[0]
for r in range(9):
    jobs = [(n, k) for n in V for k in (0, 1)]; random.Random(r).shuffle(jobs)
    for n, k in jobs:
        f, o = V[n]; [step(f, o, i) for i in range(10)]; wait()
        if k:
            a = time.perf_counter(); [step(f, o, i) for i in range(200)]; wait(); t = {'whole block': 5 * (time.perf_counter() - a)}
        else:
            T = []
            for i in range(200): wait(); a = time.perf_counter(); step(f, o, i); wait(); T.append(1e3 * (time.perf_counter() - a))
            t = {'each step, median': S.median(T), 'each step, mean': S.mean(T)}
        if r > 1: [R[n][q].append(round(v, 3)) for q, v in t.items()]
print('JSON ' + json.dumps(R))
