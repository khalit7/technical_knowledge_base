"""Everything lesson 11 needs a card for, in parts of under a minute each; run every part on a card that nobody else uses:   on_card.py programs | late | waits | queue | first | steps | copies | loop | memory | claims
PYTHONPATH must name the course's src/world and src/model. Writes one entry per part into card.json. Times are lists or [median, lowest, highest] in ms; "other card, % busy" is read before and after."""
import json, os, re, statistics, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); C = H + '/code'; F = H + '/card.json'
part = sys.argv[1]; R = {}


def smi():
    try: return [int(x) for x in subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.split()][1:]
    except Exception: return []
def scrub(s): return re.sub(r'(?<![\w/:.])(?:/[\w.+@~-]+)+/(?=[\w.+-])', '', s)
def run(name, **env):
    e = {k: v for k, v in os.environ.items() if 'ALLOC_CONF' not in k}; r = subprocess.run([sys.executable, '-B', name + '.py'], cwd=C, env={**e, **env}, capture_output=True, text=True)
    return {'out': scrub(r.stdout).rstrip('\n'), **({'err': scrub(r.stderr).strip('\n')} if r.returncode else {})}


busy = smi()
if part == 'programs':
    R = {'puzzle': [run('puzzle')['out'] for _ in range(5)], 'ahead': [run('ahead')['out'] for _ in range(3)], 'use_timing': [run('use_timing')['out'] for _ in range(3)], 'three_numbers': run('three_numbers')}
elif part == 'late':
    named = lambda r: re.findall(r'File "late\w*.py", line (\d+), in <module>\n\s+(.*?)(?:  +#.*)?\n', r.get('err', ''))[-1:]
    R = {'as usual': run('late'), 'blocking': run('late', CUDA_LAUNCH_BLOCKING='1')}
    R['line named, 6 runs'] = {'late': [named(run('late')) for _ in range(6)], 'late, blocking': [named(run('late', CUDA_LAUNCH_BLOCKING='1')) for _ in range(3)], 'no work before': [named(run('../late_quiet')) for _ in range(6)]}
    s = open(C + '/late.py').read(); g = s.replace('    print(twice.item())', '    try: print(twice.item())\n    except Exception as e: print(type(e).__name__)\nfor what in ("torch.zeros(2, device=device)", "table.cpu()", "torch.cuda.synchronize()", "torch.zeros(2) + 1"):\n    try: eval(what); print(what, "works")\n    except Exception as e: print(what, type(e).__name__, str(e).splitlines()[0])')
    r = subprocess.run([sys.executable, '-c', g], capture_output=True, text=True); R['afterwards'] = r.stdout.strip()
elif part == 'memory':
    R = {'pieces': run('pieces'), 'pieces_first45': run('pieces_first45'), 'pieces, expandable': run('pieces', PYTORCH_ALLOC_CONF='expandable_segments:True'), **{f'growing, {n}, limit {l} MB': run('../growing', LIMIT=l, **v) for l in ('2200', '2300', '2400') for n, v in (('as usual', {}), ('expandable', {'PYTORCH_ALLOC_CONF': 'expandable_segments:True'}))}, 'growing, expandable by the old name, limit 2200 MB': run('../growing', LIMIT='2200', PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True'), 'more': json.loads(run('../more_memory')['out'])}
else:
    import torch
    import torch.nn.functional as fn
    torch.set_num_threads(4); d = 'cuda'; wait = torch.cuda.synchronize; clock = time.perf_counter
    med = lambda t: [round(f(t), 4) for f in (statistics.median, min, max)]
    def ms(f, n=20, warm=3, end=True):
        for _ in range(warm): f()
        t = []
        for _ in range(n):
            wait(); a = clock(); f()
            if end: wait()
            t.append(1e3 * (clock() - a))
        wait(); return med(t)
    R['card'] = torch.cuda.get_device_name(0); R['torch'] = torch.__version__
if part == 'waits':
    a = torch.randn(8192, 8192, device=d); small = torch.randn(1000, device=d); one = small.sum(); other = torch.randn(1000)
    lines = {'nothing': lambda: None, '.item()': lambda: one.item(), 'print': lambda: print(one, file=open(os.devnull, 'w')), '.cpu()': lambda: small.cpu(), '.tolist()': lambda: small.tolist(), 'if one > 0': lambda: 1 if one > 0 else 0, 'synchronize': wait,
             'small[small > 0]': lambda: small[small > 0], 'nonzero': lambda: small.nonzero(), 'isnan().any() in if': lambda: 1 if small.isnan().any() else 0,
             'small + 1': lambda: small + 1, 'torch.where': lambda: torch.where(small > 0, small, 0.), '.shape': lambda: small.shape, 'print shape': lambda: print(small.shape, file=open(os.devnull, 'w')), '.detach()': lambda: small.detach(), 'zeros on the card': lambda: torch.zeros(1000, device=d), '.to(card) ordinary, 4 kB': lambda: other.to(d), '.to(card) non_blocking, ordinary, 4 kB': lambda: other.to(d, non_blocking=True), 'del': lambda: None}
    R['ms for the line, one matmul in the queue'] = {}; R['ms for the line, nothing in the queue'] = {}
    for k, f in lines.items():
        for busy_card in (True, False):
            t = []
            for _ in range(13):
                wait()
                if busy_card: b = a @ a
                s = clock(); f(); t.append(1e3 * (clock() - s))
            wait(); R['ms for the line, one matmul in the queue' if busy_card else 'ms for the line, nothing in the queue'][k] = med(t[3:])
elif part == 'queue':
    a = torch.randn(4096, 4096, device=d); [a @ a for _ in range(3)]; s = torch.randn(10, device=d); [s + 1 for _ in range(10)]; R['ms of one 4096 matmul'] = ms(lambda: a @ a)
    out = torch.empty_like(a)
    for r in range(3):          # how many calls get into the queue before one has to wait
        wait(); t = []; t0 = clock()
        for _ in range(1500): x = clock(); torch.mm(a, a, out=out); t.append(1e3 * (clock() - x))
        ran = 1e3 * (clock() - t0); wait(); slow = [i for i, v in enumerate(t) if v > .5]
        R[f'run {r}'] = {'first calls over 0.5 ms': slow[:8], 'how many': len(slow), 'median before': med(t[:slow[0]] if slow else t), 'median after': med(t[slow[0]:]) if slow else None, 'python done, card done': [round(ran, 1), round(1e3 * (clock() - t0), 1)]}
    b = torch.randn(8192, 8192, device=d); [b @ b for _ in range(3)]
    for r in range(2):          # small calls behind one long one
        wait(); [b @ b for _ in range(6)]; t = []
        for _ in range(4000): x = clock(); torch.add(s, 1, out=s); t.append(1e3 * (clock() - x))
        wait(); slow = [i for i, v in enumerate(t) if v > 1]; R[f'small calls, run {r}'] = {'over 1 ms': slow[:8], 'ms': [round(t[i], 1) for i in slow[:8]], 'median': statistics.median(t)}
elif part == 'steps':
    from model import GPTConfig, get_batch, make_model, make_optimizer, train_step
    def loop(cfg, every, steps=100, python_ms=0.):
        x, y = get_batch(cfg, 0, d); model = make_model(cfg, d); opt = make_optimizer(model); [train_step(model, opt, x, y) for _ in range(5)]; t = []
        for _ in range(5):
            wait(); a = clock()
            for i in range(steps):
                if python_ms:
                    z = clock()
                    while 1e3 * (clock() - z) < python_ms: pass
                loss = train_step(model, opt, x, y)
                if every and i % every == 0: loss.item()
            wait(); t.append(1e3 * (clock() - a) / steps)
        return med(t)
    small, large = GPTConfig(), GPTConfig(batch_size=64, d_model=512, n_head=8)
    for name, cfg in (('batch 8, width 256', small), ('batch 64, width 512', large)):
        x, y = get_batch(cfg, 0, d); model = make_model(cfg, d); opt = make_optimizer(model); f = lambda: train_step(model, opt, x, y); R[name] = {'python alone': ms(f, end=False), 'until the card is done': ms(f)}
        R[name]['per step, never'] = loop(cfg, 0); R[name]['per step, every 10th'] = loop(cfg, 10); R[name]['per step, .item() in every step'] = loop(cfg, 1)
    for w in (3., 6.): R[f'batch 64, width 512, {w:.0f} ms of other Python work in each step'] = {'never': loop(large, 0, python_ms=w), 'every 10th': loop(large, 10, python_ms=w), 'every step': loop(large, 1, python_ms=w)}
elif part == 'copies':
    def ways(shape, dtype, n):
        base = torch.ones(shape, dtype=dtype); res = {'MB': base.nbytes / 1e6}
        for pin in (False, True):
            x = base.pin_memory() if pin else base
            for nb in (False, True):
                back, done = [], []
                for i in range(n + 3):
                    wait(); a = clock(); y = x.to(d, non_blocking=nb); b = clock(); wait(); c = clock(); back.append(1e3 * (b - a)); done.append(1e3 * (c - a))
                res[f"{'pinned' if pin else 'ordinary'}, non_blocking={nb}"] = {'python is back': med(back[3:]), 'copy is done': med(done[3:])}
        t, u = [], []
        for i in range(n):
            fresh = base.clone(); a = clock(); p = fresh.pin_memory(); t.append(1e3 * (clock() - a)); wait(); a = clock(); y = fresh.pin_memory().to(d, non_blocking=True); wait(); u.append(1e3 * (clock() - a)); del p
        res['pin_memory() itself'] = med(t); res['pin in the loop and copy'] = med(u); return res
    a = torch.randn(8192, 8192, device=d); [a @ a for _ in range(3)]
    def behind(n_el, dtype, k=8):       # python is back after ... ms, with one matmul (about 16 ms) in the queue
        res = {}
        for pin in (False, True):
            x = torch.ones(n_el, dtype=dtype); x = x.pin_memory() if pin else x
            for nb in (False, True):
                t = []
                for _ in range(k + 2): wait(); b = a @ a; s = clock(); y = x.to(d, non_blocking=nb); t.append(1e3 * (clock() - s))
                wait(); res[f"{'pinned' if pin else 'ordinary'}, non_blocking={nb}"] = med(t[2:])
        return res
    R['behind one matmul, python is back'] = {'x of the small GPT, 4 kB': behind(512, torch.long), '32 kB': behind(8000, torch.float32), '100 kB': behind(25_000, torch.float32), '256 pictures, 154 MB': behind(256 * 3 * 224 * 224, torch.float32)}
    R['small GPT, x'] = ways((8, 64), torch.long, 20); R['1 MB'] = ways((250_000,), torch.float32, 20); R['64 MB'] = ways((16_000_000,), torch.float32, 10); R['256 pictures'] = ways((256, 3, 224, 224), torch.float32, 10)
elif part == 'loop':
    # a loop of 40 steps with a batch of pictures: a matmul stands for the step; the other Python work of a step is a pause of the given ms
    pics = [torch.randn(256, 3, 224, 224) for _ in range(2)]; pinned = [p.pin_memory() for p in pics]; a = torch.randn(8192, 8192, device=d); [a @ a for _ in range(3)]
    def loop(src, nb, work, n=40):
        wait(); s = clock()
        for i in range(n):
            x = src[i % 2].to(d, non_blocking=nb); y = x.sum(); b = a @ a; z = clock()
            while 1e3 * (clock() - z) < work: pass
        wait(); return 1e3 * (clock() - s) / n
    for work in (0., 20.): R[f'{work:.0f} ms of other Python work'] = {f"{'pinned' if src is pinned else 'ordinary'}, non_blocking={nb}": med([loop(src, nb, work) for _ in range(3)]) for src in (pics, pinned) for nb in (False, True)}
    from model import GPTConfig, get_batch, make_model, make_optimizer, train_step
    cfg = GPTConfig(); model = make_model(cfg, d); opt = make_optimizer(model); xs = [get_batch(cfg, i) for i in range(8)]; ps = [(x.pin_memory(), y.pin_memory()) for x, y in xs]
    def small(src, nb, n=200):
        wait(); s = clock()
        for i in range(n): x, y = src[i % 8]; train_step(model, opt, x.to(d, non_blocking=nb), y.to(d, non_blocking=nb))
        wait(); return 1e3 * (clock() - s) / n
    small(xs, False); R['small GPT, ms for each step'] = {f"{'pinned' if src is ps else 'ordinary'}, non_blocking={nb}": med([small(src, nb) for _ in range(5)]) for src in (xs, ps) for nb in (False, True)}
elif part == 'first':
    P = '''
import time; t0 = time.perf_counter()
import torch, json
now = time.perf_counter; r = {}
a = now(); torch.zeros(1, device="cuda"); torch.cuda.synchronize(); r["the first line on the card"] = now() - a
x = torch.randn(4096, 4096, device="cuda"); torch.cuda.synchronize(); t = []
def once():
    torch.cuda.synchronize(); a = now(); y = x @ x; torch.cuda.synchronize(); return now() - a
r["matmuls 1 to 6"] = [once() for _ in range(6)]
torch.cuda.empty_cache(); r["after empty_cache"] = once(); r["and the next"] = once()
x = torch.randn(4095, 4095, device="cuda"); r["another size, 1 to 3"] = [once() for _ in range(3)]
print(json.dumps({k: [round(1e3 * w, 3) for w in v] if isinstance(v, list) else round(1e3 * v, 3) for k, v in r.items()}))'''
    R['fresh process, 5 times'] = [json.loads(subprocess.run([sys.executable, '-c', P], capture_output=True, text=True).stdout) for _ in range(5)]
    a = torch.zeros(4, device=d); R['a small sum: wait each time'] = ms(lambda: a + 1, 200); R['synchronize with nothing to wait for'] = ms(lambda: None, 200)
    def many():
        for _ in range(1000): a + 1
    R['1,000 small sums, wait once'] = ms(many, 10); import torch.utils.benchmark as tb; b = torch.randn(8192, 8192, device=d); m = tb.Timer('b @ b', globals={'b': b}).blocked_autorange(min_run_time=1.); R['benchmark.Timer, ms'] = {'median': 1e3 * m.median, 'iqr': 1e3 * m.iqr, 'blocks': len(m.times), 'per block': m.number_per_run}
if part == 'claims':     # what sections 1 and 4 and Advanced A2 say beside their programs
    src = open(C + '/late.py').read().replace('([7, 42], [7, 43])', '([7, 43],)'); L = src.split('\n'); assert '[7, 43],)' in src
    def where(code):
        r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True); n = re.findall(r'File "<string>", line (\d+)', r.stderr); return code.split('\n')[int(n[-1]) - 1].split('#')[0].strip() if n else None
    R['one step only, line named'] = {'with the matmul': [where(src) for _ in range(6)], 'without it': [where(src.replace('b = a @ a', 'pass')) for _ in range(6)]}
    a = torch.randn(8192, 8192, device=d); table = torch.zeros(43, 32, device=d); x = torch.tensor([7, 42], device=d); f = torch.tensor([.5], device=d); [a @ a for _ in range(3)]; R['errors behind one matmul: ms until Python has them'] = {}
    for n, g in (('shape: table @ table', lambda: table @ table), ('dtype: table[f]', lambda: table[f]), ('dtype: table @ whole numbers', lambda: table @ torch.ones(32, 2, dtype=torch.long, device=d)), ('device: table + a CPU tensor', lambda: table + torch.zeros(43, 32))):
        t, say = [], None
        for _ in range(10):
            wait(); b = a @ a; s = clock()
            try: g()
            except Exception as e: say = type(e).__name__ + ': ' + str(e).split('\n')[0]
            t.append(1e3 * (clock() - s))
        R['errors behind one matmul: ms until Python has them'][n] = [med(t), say]
    wait(); R['works after them'] = float((table[x] + 1).sum()); R['timer 1 and timer 2 by size'] = {}; R['three calls after a wait'] = {}
    for n in (2048, 4096, 8192):
        a = torch.randn(n, n, device=d); one, two, c = [], [], [[], [], []]
        for _ in range(3): b = a @ a
        for _ in range(10):
            wait(); s = clock(); b = a @ a; one.append(1e3 * (clock() - s)); wait(); s = clock(); b = a @ a; wait(); two.append(1e3 * (clock() - s)); wait()
            for i in range(3): s = clock(); b = a @ a; c[i].append(1e3 * (clock() - s))
        R['timer 1 and timer 2 by size'][n] = [med(one), med(two)]; R['three calls after a wait'][n] = [med(v) for v in c]
R['other card, % busy'] = [busy, smi()]
out = json.load(open(F)) if os.path.exists(F) else {}; out[part] = R; json.dump(out, open(F, 'w'), indent=1); print(json.dumps(R, indent=1))
