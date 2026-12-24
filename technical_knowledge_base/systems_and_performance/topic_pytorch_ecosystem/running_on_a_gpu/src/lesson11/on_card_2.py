"""Review round 1: what the text says about causes and about PyTorch's rules for memory. Same use as on_card.py:   on_card_2.py blocks | causes | pause (review round 2)     Adds one entry per part to card.json. Times are [median, lowest, highest] in ms."""
import json, os, statistics, subprocess, sys, time
F = os.path.dirname(os.path.abspath(__file__)) + '/card.json'; part = sys.argv[1]; R = {}
def py(code, **env):
    p = subprocess.run([sys.executable, '-B', '-c', code], env={**{k: v for k, v in os.environ.items() if 'ALLOC_CONF' not in k}, **env}, capture_output=True, text=True); return p.stdout.strip() if p.returncode == 0 else [p.stdout.strip(), p.stderr.strip()[-600:]]


if part == 'blocks':
    HEAD = '''import torch
total = torch.cuda.get_device_properties(0).total_memory; torch.cuda.set_per_process_memory_fraction(LIMIT * 1e6 / total)
A = lambda: [round(torch.cuda.memory_allocated() / 1e6), round(torch.cuda.memory_reserved() / 1e6)]
'''
    HOLES = HEAD + '''k = [torch.zeros(SIZE * 250_000, device="cuda") for _ in range(COUNT)]; out = [A()]; del k[::2]; out.append(A())
try: x = torch.zeros(25_000_000, device="cuda"); print(out, "works", A())
except torch.OutOfMemoryError: print(out, "fails", A())'''
    R['drop every second one, then 100 MB'] = {f'{c} of {s} MB, {n}': py(HOLES.replace('SIZE', str(s)).replace('COUNT', str(c)).replace('LIMIT', '1000'), **v) for s, c in ((10, 90), (45, 20), (60, 16)) for n, v in (('as usual', {}), ('expandable', {'PYTORCH_ALLOC_CONF': 'expandable_segments:True'}))}
    R['reserved for one tensor of so many MB'] = py('import torch, json\nr = {}\nfor n in (1, 25, 100_000, 250_000, 500_000, 1_250_000, 2_500_000, 2_750_000, 5_000_000, 25_000_000, 250_000_000):\n    x = torch.empty(n, device="cuda"); r[n * 4 / 1e6] = torch.cuda.memory_reserved() / 1e6; del x; torch.cuda.empty_cache()\nprint(json.dumps(r))')
    # one temporary of 240 MB, then a kept one of 96, then a temporary of 240 again: the first round of growing.py, step by step
    STEP = HEAD.replace('LIMIT', '3000') + '''out = []
w = torch.empty(240 * 250_000, device="cuda"); out.append(A()); del w; k = torch.empty(96 * 250_000, device="cuda"); out.append(A()); w = torch.empty(240 * 250_000, device="cuda"); out.append(A()); print(out)'''
    R['240, dropped, 96 kept, 240 again'] = {n: py(STEP, **v) for n, v in (('as usual', {}), ('expandable', {'PYTORCH_ALLOC_CONF': 'expandable_segments:True'}))}
elif part == 'causes':
    LATE = 'import torch, traceback\ndevice = "cuda"; a = torch.randn(8192, 8192, device=device); table = torch.zeros(43, 32, device=device)\nWARM\nx = torch.tensor([7, 43], device=device); b = a @ a\ntry:\n    n = "look-up"; rows = table[x]\n    n = "sum"; total = rows.sum()\n    n = "times 2"; twice = total * 2\n    n = ".item()"; twice.item()\nexcept Exception: print(n)'
    R['one wrong step: where Python hears of it'] = {n: [py(LATE.replace('WARM', w)) for _ in range(3)] for n, w in (('sum never used before', 'pass'), ('sum used once before', 'table.sum(); torch.cuda.synchronize()'))}
    R['who pins'] = py('import torch, threading\nfrom torch.utils.data import DataLoader\nimport torch.utils.data._utils.pin_memory as pm\no = pm.pin_memory\ndef f(d, dev=None):\n    if isinstance(d, torch.Tensor): seen.append("the main thread" if threading.current_thread() is threading.main_thread() else "a thread of its own")\n    return o(d, dev)\npm.pin_memory = f; r = {}\nfor w in (0, 1):\n    seen = []; b = next(iter(DataLoader(torch.arange(2.), batch_size=2, num_workers=w, pin_memory=True))); r[w] = [b.is_pinned(), seen[0]]\nprint(r)')
    import torch
    torch.set_num_threads(4); d = 'cuda'; wait = torch.cuda.synchronize; clock = time.perf_counter; med = lambda t: [round(f(t), 4) for f in (statistics.median, min, max)]
    a = torch.randn(8192, 8192, device=d); [a @ a for _ in range(3)]
    def behind(f, k=8, queue=True):
        t = []
        for _ in range(k + 2):
            wait(); b = a @ a if queue else None; s = clock(); y = f(); t.append(1e3 * (clock() - s)); del y
        wait(); return med(t[2:])
    R['ordinary memory, non_blocking=True, python is back: behind a matmul, queue empty'] = {n: [behind(lambda: x.to(d, non_blocking=True)), behind(lambda: x.to(d, non_blocking=True), queue=False)] for n in (4_000, 32_000, 64_000, 100_000, 250_000, 1_000_000, 4_000_000, 64_000_000) for x in [torch.ones(n // 4)]}
    v = torch.zeros(4, device=d); s = []
    for _ in range(10):
        wait(); t0 = clock(); [v + 1 for _ in range(1000)]; t1 = clock(); wait(); s.append((1e3 * (t1 - t0), 1e3 * (clock() - t0)))
    R['1,000 sums of four numbers: handed over, done'] = [med([q[i] for q in s]) for i in (0, 1)]
    big = torch.randn(50_000_000, device=d); R['one sum of 50 million numbers with one: handed over, done'] = [behind(lambda: big + 1, queue=False)]; t = []
    for _ in range(8): wait(); t0 = clock(); y = big + 1; wait(); t.append(1e3 * (clock() - t0))
    R['one sum of 50 million numbers with one: handed over, done'].append(med(t)); del big, y
    pics = torch.ones(256, 3, 224, 224); pin = pics.pin_memory(); wait()
    def loop(copy, mat, src=pin, n=40):
        wait(); s = clock()
        for _ in range(n):
            if copy: x = src.to(d, non_blocking=True)
            if mat: b = a @ a
        wait(); return 1e3 * (clock() - s) / n
    R['a round of the loop, ms'] = {'only the matmul': med([loop(0, 1) for _ in range(3)]), 'only the copy, pinned': med([loop(1, 0) for _ in range(3)]), 'only the copy, ordinary': med([loop(1, 0, pics) for _ in range(3)]), 'both, pinned': med([loop(1, 1) for _ in range(3)])}
    def err(f):
        t = []; say = 'no error'
        for _ in range(6):
            wait(); b = a @ a; s = clock()
            try: f()
            except Exception as e: say = type(e).__name__ + ': ' + str(e)[:80]
            t.append(1e3 * (clock() - s)); wait()
        return [med(t[1:]), say]
    neg = torch.tensor([-1], device=d); tab = torch.arange(43., device=d); m = -torch.eye(3, device=d)
    R['row -1 of 43'] = [tab[neg].item(), bool(neg.max() < 43)]; R['cholesky of a bad table, behind a matmul'] = err(lambda: torch.linalg.cholesky(m))
    torch.cuda.set_per_process_memory_fraction(4e9 / torch.cuda.get_device_properties(0).total_memory); R['out of memory, behind a matmul'] = err(lambda: torch.empty(2_000_000_000, device=d)); R['torch'] = torch.__version__
else:
    LATE = 'import torch\nd = "cuda"; a = torch.randn(8192, 8192, device=d); table = torch.zeros(43, 32, device=d); host = torch.ones(1000)\nx = torch.tensor([7, 43], device=d); b = a @ a\ntry:\n    n = "look-up"; rows = table[x]\n    REST\nexcept Exception: print(n)\nelse: print("no error")'
    CHAIN = 'n = "sum"; total = rows.sum()\n    n = "times 2"; twice = total * 2\n    n = ".item()"; twice.item()'
    R['one wrong step, line named'] = {n: [py(LATE.replace('REST', CHAIN), **v) for _ in range(3)] for n, v in (('as usual', {}), ('CUDA_MODULE_LOADING=EAGER', {'CUDA_MODULE_LOADING': 'EAGER'}))}
    R['a wrong look-up, then only a copy to the card'] = {n: [py(LATE.replace('REST', 'n = "the copy"; y = host.to(d%s)' % t)) for _ in range(3)] for n, t in (('plain', ''), ('non_blocking=True', ', non_blocking=True'))}
    import torch
    torch.set_num_threads(4); d = 'cuda'; wait = torch.cuda.synchronize; clock = time.perf_counter; med = lambda t: [round(f(t), 3) for f in (statistics.median, min, max)]
    a = torch.randn(8192, 8192, device=d); [a @ a for _ in range(5)]; pin = torch.ones(256, 3, 224, 224).pin_memory(); wait(); ev = lambda: torch.cuda.Event(enable_timing=True)
    def loop(copy, mat, n=40):
        t = []; wait(); s = clock()
        for _ in range(n):
            e = [ev(), ev(), ev()]; e[0].record()
            if copy: x = pin.to(d, non_blocking=True)
            e[1].record()
            if mat: b = a @ a
            e[2].record(); t.append(e)
        wait(); return {'a round': round(1e3 * (clock() - s) / n, 2), 'copy, on the card': med([q[0].elapsed_time(q[1]) for q in t[3:]]), 'matmul, on the card': med([q[1].elapsed_time(q[2]) for q in t[3:]])}
    R['a round, measured on the card'] = {n: [loop(c, m) for _ in range(2)] for n, c, m in (('matmul', 0, 1), ('copy', 1, 0), ('both', 1, 1))}
    def gap(ms, n=60):
        t = []; wait()
        for _ in range(n):
            if ms:
                wait(); s = clock()
                while 1e3 * (clock() - s) < ms: pass
            e = ev(), ev(); e[0].record(); b = a @ a; e[1].record(); t.append(e)
        wait(); return med([p.elapsed_time(q) for p, q in t[5:]])
    R['matmul on the card after so many ms without work'] = {str(ms): [gap(ms) for _ in range(2)] for ms in (0, 2, 5.4, 10)}
    def back(x):
        t = []
        for _ in range(8): wait(); b = a @ a; s = clock(); y = x.to(d, non_blocking=True); t.append(1e3 * (clock() - s))
        wait(); return med(t)
    R['ordinary memory, non_blocking=True, behind a matmul: python is back, by bytes'] = {n: back(torch.ones(n // 4)) for n in (1_000_000, 2_000_000, 2_097_152, 2_097_156, 2_200_000, 4_000_000)}; R['torch'] = torch.__version__
out = json.load(open(F)); out[('round 2, ' if part == 'pause' else 'round 1, ') + part] = R; json.dump(out, open(F, 'w'), indent=1); print(json.dumps(R, indent=1))
