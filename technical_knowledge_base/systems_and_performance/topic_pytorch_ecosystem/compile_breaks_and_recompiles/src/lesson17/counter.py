"""counter.py: the small GPT with self.steps += 1 in its forward, compiled: the seconds of each of the first 12 steps; then, in turns, a step of it, of the compiled model without the counter and of the eager model, ms (7 rounds of 100). One JSON line."""
import importlib.util, json, random, statistics as S, sys, time, torch
import model as W0
torch.set_num_threads(4); d = 'cuda' if torch.cuda.is_available() else 'cpu'; wait = torch.cuda.synchronize if d == 'cuda' else (lambda: None); V = {}; R = {}
for k in ('eager', 'compiled', 'compiled, counter'):
    sp = importlib.util.spec_from_file_location('model_' + str(len(V)), W0.__file__); M = importlib.util.module_from_spec(sp); sys.modules[sp.name] = M; sp.loader.exec_module(M)
    class Counting(M.GPT):
        steps = 0
        def forward(self, idx, targets=None): self.steps += 1; return super().forward(idx, targets)
    cfg = M.GPTConfig(); m = M.make_model(cfg, d)
    if 'counter' in k: m.__class__ = Counting
    opt = torch.optim.AdamW(m.parameters(), lr=6e-4); f = m if k == 'eager' else torch.compile(m); data = [M.get_batch(cfg, i, d) for i in range(20)]
    def step(i, f=f, opt=opt, data=data): _, l = f(*data[i % 20]); l.backward(); opt.step(); opt.zero_grad()
    t = []
    for i in range(12): wait(); a = time.perf_counter(); step(i); wait(); t.append(round(time.perf_counter() - a, 4))
    V[k] = (step, []); R[k] = {'first 12, s': t}
for r in range(8):
    o = list(V); random.Random(r).shuffle(o)
    for k in o:
        f, T = V[k]; [f(i) for i in range(5)]; wait(); a = time.perf_counter(); [f(i) for i in range(100)]; wait()
        if r: T.append(10 * (time.perf_counter() - a))
for k in V: T = V[k][1]; R[k]['steady'] = [round(v, 3) for v in (S.median(T), min(T), max(T))]
print('JSON ' + json.dumps(R))
