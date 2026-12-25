"""causes.py <seed> <end of time, s>: the puzzle's two causes, all eight versions in one program, in random turns: with and without the alarm, fade as a float or as a tensor, eager and compiled.
Each version loads model.py as a module of its own, so that none finds the compiled code of another. Prints one JSON line: for each version the ms of a step in each round (100 steps, after 5 that do not count).
The rounds of all versions belong together, so differences can be taken round by round. (The idea of putting all eight into one run is the technical reviewer's.)"""
import importlib.util, json, os, random, sys, time, torch
import model as W0
torch.set_num_threads(4); t0 = time.time(); seed, end = int(sys.argv[1]), float(sys.argv[2]); d = 'cuda' if torch.cuda.is_available() else 'cpu'; wait = torch.cuda.synchronize if d == 'cuda' else (lambda: None); V = {}
def body(alarm):
    def one(self, x):
        x = x + self.fade * self.attn(self.ln1(x))
        if x.isnan().any(): print('a number is broken')
        return x + self.mlp(self.ln2(x))
    def none(self, x):
        x = x + self.fade * self.attn(self.ln1(x))
        return x + self.mlp(self.ln2(x))
    return one if alarm else none
for alarm in (1, 0):
    for number in ('float', 'tensor'):
        for how in ('eager', 'compiled'):
            sp = importlib.util.spec_from_file_location(f'model_{len(V)}', W0.__file__); M = importlib.util.module_from_spec(sp); sys.modules[sp.name] = M; sp.loader.exec_module(M)
            M.Block.forward = body(alarm); cfg = M.GPTConfig(); m = M.make_model(cfg, d); opt = torch.optim.AdamW(m.parameters(), lr=6e-4); f = torch.compile(m) if how == 'compiled' else m; data = [M.get_batch(cfg, i, d) for i in range(20)]
            def step(i, v, f=f, opt=opt, data=data, B=M.Block, number=number):
                B.fade = v if number == 'float' else torch.tensor(v, device=d)
                _, l = f(*data[i % 20]); l.backward(); opt.step(); opt.zero_grad()
            for i in range(6): step(i, (i + 1) / 100)
            V[f'{"alarm" if alarm else "no alarm"}, {number}, {how}'] = (step, [])
ready = time.time() - t0; r = 0; rnd = random.Random(seed); load = os.getloadavg()[0]
while time.time() - t0 < end and r < 24:
    o = list(V); rnd.shuffle(o)
    for k in o:
        f, T = V[k]; [f(i, 1.0) for i in range(5)]; wait(); a = time.perf_counter(); [f(i, 1.0) for i in range(100)]; wait()
        if r: T.append(round(10 * (time.perf_counter() - a), 3))
    r += 1
print('JSON ' + json.dumps({'ready, s': round(ready, 1), 'load before and after': [round(load, 1), round(os.getloadavg()[0], 1)], 'rounds': {k: T for k, (f, T) in V.items()}}))
