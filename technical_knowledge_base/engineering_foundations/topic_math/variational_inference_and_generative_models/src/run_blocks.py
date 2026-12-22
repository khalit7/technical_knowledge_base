"""Runs the blocks of build_it.py in one process and writes out/blocks.json (code and real output); then block 3 with seeds 0 to 4 into out/seeds.json.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/run_blocks.py"""
import contextlib, io, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); B, space = {}, {}; blocks = re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:]
for i, c in enumerate(blocks, 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    B[f'b{i}'] = dict(code=c.strip(), out=out.getvalue()); print(out.getvalue())
json.dump(B, open(os.path.join(H, 'out/blocks.json'), 'w'), indent=1)
g = space['np'].random.default_rng(5); n = 4_000_000; np, torch = space['np'], space['torch']      # the network's squared error on fresh numbers, beside the lowest possible one
sd = .4 * 200 ** g.random(n); e = g.standard_normal(n); x = np.where(g.random(n) < 1/3, 10., -5.) + sd * e; w = space['share'] * np.exp(-((x[:, None] - space['clean']) / sd[:, None]) ** 2 / 2)
best = (w * (x[:, None] - space['clean']) / sd[:, None]).sum(1) / w.sum(1)
with torch.no_grad(): net = space['net_guess'](torch.tensor(x, dtype=torch.float32), torch.tensor(sd, dtype=torch.float32)).numpy()
low = 0; z = np.linspace(-8, 8, 4001); h = np.exp(-z * z / 2); h /= h.sum(); D, P = space['clean'], space['share']                     # exact: the average over levels, pauses and noises, on a grid
for s in .4 * 200 ** ((np.arange(400) + .5) / 400):
    for d, p in zip(D, P): y = d + s * z; v = P * np.exp(-((y[:, None] - D) / s) ** 2 / 2); low += p * (h * (z - (v * (y[:, None] - D) / s).sum(1) / v.sum(1)) ** 2).sum() / 400
loss = dict(lowest=float(low), network=float(low + ((net - best) ** 2).mean())); print(loss); json.dump(loss, open(os.path.join(H, 'out/loss.json'), 'w'))
seeds = []
for s in range(5):
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(blocks[2].replace('manual_seed(0)', f'manual_seed({s})'), 'seed', 'exec'), space)
    W, np = space['walk_back'], space['np']; r = [float(space['trained'](np.array([5.2]), 8.)[0])]
    for lad in (space['six'], space['hundred']): x = W(space['trained'], lad); r += [float((x > 2.5).mean()), float((np.minimum(abs(x + 5), abs(x - 10)) < .5).mean())]
    seeds.append(r); print(s, [round(v, 3) for v in r])
json.dump(seeds, open(os.path.join(H, 'out/seeds.json'), 'w'))
