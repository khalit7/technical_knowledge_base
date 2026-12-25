"""steady.py <batch> <width> <layers> <steps per round> <versions, comma>: versions of the small GPT in turns, inside one program. Each version loads model.py as a module of its own, so that none finds
the compiled code of another. eager; whole: torch.compile(model); blocks: block.compile() for each block; open: like whole, but its first batch has another size, so that the version in use leaves the size open.
Prints one JSON line: the first six steps, then median, lowest and highest of 7 rounds, ms for a step; losses; load average."""
import importlib.util, json, os, random, statistics as S, sys, time, torch
import model as W0
torch.set_num_threads(4); B, W, L, N = map(int, sys.argv[1:5]); d = 'cuda' if torch.cuda.is_available() else 'cpu'; wait = torch.cuda.synchronize if d == 'cuda' else (lambda: None); V = {}; R = {'batch': B, 'width': W, 'layers': L, 'load before': os.getloadavg()[0]}
for k in sys.argv[5].split(','):
    sp = importlib.util.spec_from_file_location('model_' + k, W0.__file__); M = importlib.util.module_from_spec(sp); sys.modules['model_' + k] = M; sp.loader.exec_module(M)
    cfg = M.GPTConfig(batch_size=B, d_model=W, n_head=W // 64, n_layer=L); m = M.make_model(cfg, d); opt = torch.optim.AdamW(m.parameters(), lr=6e-4); data = [M.get_batch(cfg, i, d) for i in range(20)]
    if k == 'blocks': [b.compile() for b in m.blocks]
    f = torch.compile(m) if k in ('whole', 'open') else m
    def step(i, f=f, opt=opt, data=data, b=B):
        x, y = data[i % 20]; _, l = f(x[:b], y[:b]); l.backward(); opt.step(); opt.zero_grad(); return l.detach()
    t = []; losses = []
    for i in range(6):
        wait(); a = time.perf_counter(); l = step(i, b=B * 5 // 8 if k == 'open' and i == 0 else B); wait(); t.append(round(1e3 * (time.perf_counter() - a), 2)); losses.append(l.item())
    V[k] = (step, []); R[k] = {'first steps': t, 'losses': losses}
for r in range(8 if N else 0):
    o = list(V); random.Random(r).shuffle(o)
    for k in o:
        f, T = V[k]; [f(i) for i in range(5)]; wait(); a = time.perf_counter(); [f(i) for i in range(N)]; wait()
        if r: T.append(1e3 * (time.perf_counter() - a) / N)
for k in V: T = V[k][1]; R[k]['steady'] = [round(v, 3) for v in (S.median(T), min(T), max(T))] if T else None
R['load after'] = os.getloadavg()[0]; print('JSON ' + json.dumps(R))
