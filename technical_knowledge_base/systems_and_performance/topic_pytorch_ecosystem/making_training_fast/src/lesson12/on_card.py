"""Everything lesson 12 needs a card for, in parts of under a minute; run each on a card that nobody else uses:   on_card.py programs | each | path | more | waits | table | start | cost | fills | compare | both | bycard | recording | pair | workers | rounds | names; view needs no card, only the trace that table wrote
PYTHONPATH must name the course's src/world and src/model and lesson12/code. Writes one entry per part into card.json. Times in ms for one step: [median, lowest, highest]. "other card, % busy" is read before and after."""
import itertools, json, os, random, re, shutil, statistics, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); C = H + '/code'; F = os.environ.get('CARD_JSON', H + '/card.json'); TMP = os.environ.get('L12_TMP', '/nonexistent'); sys.path[:0] = [C, H]
part = sys.argv[1]; R = {}


def smi():
    try: return [int(x) for x in subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.split()][1:]
    except Exception: return []
def scrub(s): return re.sub(r'(?<![\w/:.])(?:/[\w.+@~-]+)+/(?=[\w.+-])', '', s)
def run(name, cwd=C):
    r = subprocess.run([sys.executable, '-B', name + '.py'], cwd=cwd, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]; return scrub(r.stdout).rstrip('\n')


busy = smi()
if part != 'programs':
    import torch
    from variants import load, source
    from timing import time_ms, wait
    torch.set_num_threads(4); clock = time.perf_counter; med = lambda t: [round(f(t), 3) for f in (statistics.median, min, max)]
    R['torch'] = torch.__version__; R['card'] = torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'cpu'
FOUR = ('update', 'load', 'item', 'cpu')
KEYS = {'none': (), 'all': FOUR}


def ready(names):
    """A program with these repairs, warmed up; returns (module, batches)."""
    j = load(names); b = j.endless(); [j.step(b) for _ in range(8)]; wait(); return j, b
def once(j, b, n=20):
    wait(); a = clock(); [j.step(b) for _ in range(n)]; wait(); j.losses.clear(); j.hits.clear(); return 1e3 * (clock() - a) / n
def rounds(variants, k, n=20):
    """k rounds; in each, every variant makes n steps, in a new order: slow drifts of the computer hit all alike."""
    P = {v: ready(v) for v in variants}; t = {v: [] for v in variants}; rnd = random.Random(0)
    for _ in range(k):
        o = list(variants); rnd.shuffle(o)
        for v in o: t[v].append(once(*P[v], n))
    return {' '.join(v) or 'none': med(x) for v, x in t.items()}
def kept(names, steps):
    """record() of code/table.py, for a repaired program."""
    import table
    from job import step  # noqa: F401  (the slow one is imported by table.py; replaced below)
    j = load(names); g = table.__dict__
    for f in ('load', 'forward', 'backward', 'update', 'report', 'endless'): g[f] = getattr(j, f)
    return table.record(steps)


if part == 'programs':
    R = {'whole': [run('whole') for _ in range(3)], 'parts': [run('parts') for _ in range(3)]}
elif part == 'each':        # all 16 ways to switch the four repairs on and off
    R['ms per step'] = rounds([tuple(x for x, on in zip(FOUR, c) if on) for c in itertools.product((0, 1), repeat=4)], 5)
elif part == 'more':        # popular repairs on top
    R['ms per step'] = rounds([(), FOUR, ('fused', 'load', 'item', 'cpu'), FOUR + ('nonblocking',), FOUR + ('pin', 'nonblocking'), FOUR + ('workers',), ('update', 'workers', 'item', 'cpu'), FOUR + ('workers', 'pin', 'nonblocking')], 7)
elif part == 'waits':       # which line of a step does Python stand at? No waits added
    def lines(names):
        j, b = ready(names); t = {k: [] for k in ('next(batches)', '.to(device)', 'forward', 'backward', 'update', 'loss', 'right', 'whole step')}
        import torch as th
        for i in range(105):
            c = [clock()]; m = lambda: c.append(clock())
            x, y = next(b); m()
            kw = {'non_blocking': True} if 'nonblocking' in names else {}
            x, y = x.to(j.device, **kw), y.to(j.device, **kw); m(); s, l = j.forward(x, y); m(); j.backward(l); m(); j.update(); m()
            j.losses.append(l.detach() if 'item' in names else l.item()); m()
            r = (s.argmax(-1) == y) if 'cpu' in names else (s.cpu().argmax(-1) == y.cpu()); j.hits.append(r.float().mean()); m()
            if i >= 5: [t[k].append(1e3 * (q - p)) for k, p, q in zip(t, c, c[1:])]; t['whole step'].append(1e3 * (c[-1] - c[0]))
        wait(); return {k: med(v) for k, v in t.items()}
    for v in ((), ('item',), ('item', 'cpu'), ('update', 'load'), ('update', 'load', 'item'), FOUR, FOUR + ('nonblocking',)): R[' '.join(v) or 'none'] = lines(v)
elif part == 'table':
    def rows(p, steps):
        dev = lambda e, a: getattr(e, a, 0) or 0
        return [{'name': e.key, 'calls': e.count, 'self cpu': e.self_cpu_time_total / 1e3, 'cpu total': e.cpu_time_total / 1e3, 'self card': dev(e, 'self_device_time_total') / 1e3, 'card total': dev(e, 'device_time_total') / 1e3} for e in p.key_averages()]
    def lanes(path, k):     # the k-th recorded step from the exported trace: ranges of the labels, waits, pieces of work on the card
        T = json.load(open(path))['traceEvents']; X = [e for e in T if e.get('ph') == 'X']
        parts = ('load', 'forward', 'backward', 'update', 'report'); lab = sorted((e['ts'], e['ts'] + e['dur'], e['name']) for e in X if e.get('cat') == 'user_annotation' and e['name'] in parts)
        starts = [a for a, b, n in lab if n == 'load']; a0 = starts[k]; a1 = starts[k + 1] if k + 1 < len(starts) else lab[-1][1]; ms = lambda v: round((v - a0) / 1e3, 4)
        card = sorted((e['ts'], e['ts'] + e['dur'], e['cat']) for e in X if e.get('cat') in ('kernel', 'gpu_memcpy', 'gpu_memset')); inside = [c for c in card if c[1] > a0 and c[0] < a1]
        merged = []
        for a, b, _ in inside:
            a, b = max(a, a0), min(b, a1)
            if merged and a <= merged[-1][1]: merged[-1][1] = max(b, merged[-1][1])
            else: merged.append([a, b])
        work = sum(b - a for a, b in merged); ker = {}
        for e in X:
            if e.get('cat') == 'kernel' and a0 <= e['ts'] < a1: ker[e['name'][:90]] = [ker.get(e['name'][:90], [0, 0])[0] + 1, ker.get(e['name'][:90], [0, 0])[1] + e['dur'] / 1e3]
        waits = [[ms(e['ts']), ms(e['ts'] + e['dur']), e['name']] for e in X if e.get('cat') == 'cuda_runtime' and 'Synchronize' in e['name'] and a0 <= e['ts'] < a1 and e['dur'] > 20]
        return {'step, ms': ms(a1), 'card works, ms': round(work / 1e3, 3), 'pieces of work': len(inside), 'labels': [[n, ms(a), ms(b)] for a, b, n in lab if a0 <= a < a1], 'card': [[ms(a), ms(b)] for a, b in merged], 'waits': waits, 'by kernel': dict(sorted(ker.items(), key=lambda q: -q[1][1])[:14])}
    for v in ((), FOUR, ('update',), ('update', 'load')):
        n = ' '.join(v) or 'none'; p = kept(v, 3); path = f"{TMP}/{n.replace(' ', '_')}.json"; p.export_chrome_trace(path); r = rows(p, 3)
        R[n] = {'rows': sorted(r, key=lambda e: -e['self cpu'])[:40], 'by card': [e['name'] for e in sorted(r, key=lambda e: -e['self card'])[:12]], 'labels': [e for e in r if e['name'] in ('load', 'forward', 'backward', 'update', 'report')], 'steps': [lanes(path, k) for k in range(3)], 'aten calls': sum(e['calls'] for e in r if e['name'].startswith('aten::'))}
        if v == (): R[n]['printed'] = p.key_averages().table(sort_by='self_cpu_time_total', row_limit=12)
        L = [e for e in p.events() if e.name == 'aten::linear']; t = {}
        for e in L:
            for c in [e] + list(e.cpu_children): k = c.name if c is not e else 'whole'; t[k] = t.get(k, 0) + c.cpu_time_total / len(L)
            t['self'] = t.get('self', 0) + e.self_cpu_time_total / len(L); t['card'] = t.get('card', 0) + e.device_time_total / len(L)
        R[n]['one aten::linear, us, mean'] = {k: round(x, 2) for k, x in t.items()}; R[n]['linears'] = len(L)
        if L: e = L[4]; R[n]['one aten::linear, us, the fifth'] = {'whole': e.cpu_time_total, 'self': e.self_cpu_time_total, 'card': e.device_time_total, 'children': [[c.name, c.cpu_time_total] for c in e.cpu_children]}
elif part == 'start':       # why the first steps are left out: the labels of a fresh program, recorded from its first step on; five programs
    P = '''
import json, sys, warnings; warnings.filterwarnings("ignore")
import table
from torch.profiler import profile, schedule
w, u, n = map(int, sys.argv[1:4]); b = table.endless()
with profile(schedule=schedule(wait=w, warmup=u, active=n, repeat=1)) as p:
    for _ in range(w + u + n): table.labelled_step(b); p.step()
E = [e for e in p.events() if e.name in ("load", "forward", "backward", "update", "report") and str(e.device_type).endswith("CPU")]
r = {}
for e in E: r.setdefault(e.name, []).append(round(e.cpu_time_total / 1e3, 3))
print(json.dumps(r))'''
    go = lambda *a: json.loads(subprocess.run([sys.executable, '-c', P, *map(str, a)], cwd=C, capture_output=True, text=True, check=True).stdout.strip().split('\n')[-1])
    R['from the first step on, 4 steps'] = [go(0, 0, 4) for _ in range(3)]; R['wait 5, no warm-up, 4 steps'] = [go(5, 0, 4) for _ in range(3)]; R['wait 5, warm-up 2, 4 steps'] = [go(5, 2, 4) for _ in range(3)]
elif part == 'fills':       # all four repairs and non_blocking copies: how long can Python run ahead? From an empty queue, five times: ms of Python for each step, and the line where it stood longest
    j, b = ready(FOUR + ('nonblocking',)); names = ('next(batches)', '.to(device)', 'forward', 'backward', 'update', 'report'); R['runs'] = []
    for _ in range(5):
        wait(); time.sleep(.05); got = []
        for i in range(14):
            c = [clock()]; m = lambda: c.append(clock()); x, y = next(b); m(); x, y = x.to(j.device, non_blocking=True), y.to(j.device, non_blocking=True); m(); s, l = j.forward(x, y); m(); j.backward(l); m(); j.update(); m(); j.report(s, l, y); m()
            q = [1e3 * (v - u) for u, v in zip(c, c[1:])]; got.append([round(sum(q), 2), names[q.index(max(q))], round(max(q), 2)])
        R['runs'].append(got)
elif part == 'compare':     # code/compare.py with two files: job2.py is job.py with the repaired loader, job3.py also with the repaired update
    for n, v in (('job2', ('load',)), ('job3', ('load', 'update'))): open(f'{TMP}/{n}.py', 'w').write(source(v))
    def cmp(*names):
        r = subprocess.run([sys.executable, '-B', C + '/compare.py', *names], cwd=TMP, env={**os.environ, 'PYTHONPATH': TMP + os.pathsep + os.environ['PYTHONPATH']}, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]; return r.stdout.rstrip('\n')
    R['job job2'] = [cmp('job', 'job2') for _ in range(3)]; R['job2 job3'] = [cmp('job2', 'job3') for _ in range(3)]
elif part == 'both':        # code/compare.py again: loader and update repaired, without (job3) and with (job4) the repairs of loss and scores
    for n, v in (('job3', ('load', 'update')), ('job4', FOUR)): open(f'{TMP}/{n}.py', 'w').write(source(v))
    def cmp(*names):
        r = subprocess.run([sys.executable, '-B', C + '/compare.py', *names], cwd=TMP, env={**os.environ, 'PYTHONPATH': TMP + os.pathsep + os.environ['PYTHONPATH']}, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]; return r.stdout.rstrip('\n')
    R['job3 job4'] = [cmp('job3', 'job4') for _ in range(5)]
    from torch.profiler import profile  # how many pieces of work one fused update is, and the call that sorts the table by the card's time
    j, b = ready(('fused', 'load')); x, y = j.load(b); j.forward(x, y)[1].backward()
    with profile() as p: j.opt.step(); wait()
    p.export_chrome_trace(TMP + '/fused.json'); R['fused: kernels of one update'] = sum(e.get('cat') == 'kernel' for e in json.load(open(TMP + '/fused.json'))['traceEvents'])
    R['sorted by the card'] = p.key_averages().table(sort_by='self_cuda_time_total', row_limit=3)
elif part == 'bycard':      # the table sorted by the card's own time, slow and repaired program: PyTorch's operators only
    for v in ((), FOUR): R[' '.join(v) or 'none'] = [{'name': e.key, 'calls': e.count, 'self cpu': e.self_cpu_time_total / 1e3, 'self card': e.self_device_time_total / 1e3} for e in sorted(kept(v, 3).key_averages(), key=lambda e: -e.self_device_time_total) if e.key.startswith(('aten::', 'Optim'))][:10]
elif part == 'cost':        # what the profiler itself costs: ms per step off, on, on with shapes, stacks and memory
    from torch.profiler import profile
    import table
    for v in ((), FOUR):
        j = load(v); [setattr(table, f, getattr(j, f)) for f in ('load', 'forward', 'backward', 'update', 'report', 'endless')]; b = j.endless(); [table.labelled_step(b) for _ in range(8)]
        def ten(): [table.labelled_step(b) for _ in range(10)]; wait()
        q = {}
        for name, kw in (('off', None), ('on', {}), ('on, with shapes, stacks and memory', dict(record_shapes=True, with_stack=True, profile_memory=True))):
            t = []
            for _ in range(5):
                if kw is None: wait(); a = clock(); ten(); t.append(1e2 * (clock() - a))
                else:
                    with profile(**kw) as p: j.step(b); wait(); a = clock(); ten(); t.append(1e2 * (clock() - a))
            q[name] = med(t)
        R[' '.join(v) or 'none'] = q
elif part == 'recording':   # what the recording does to each part: Python's time for load ... report, the .item() alone, the whole step; in turns, with and without the profiler, with and without a wait after each part
    import warnings; warnings.filterwarnings('ignore')
    from torch.profiler import profile, record_function
    N = ('load', 'forward', 'backward', 'update', 'report')
    def one(j, b, w, out):
        t = [clock()]
        def m():
            if w: wait()
            t.append(clock())
        with record_function('load'): x, y = j.load(b)
        m()
        with record_function('forward'): s, l = j.forward(x, y)
        m()
        with record_function('backward'): j.backward(l)
        m()
        with record_function('update'): j.update()
        m()
        with record_function('report'):
            a = clock(); j.losses.append(l.item()); i = clock() - a; j.hits.append((s.cpu().argmax(-1) == y.cpu()).float().mean())
        m(); out.append([1e3 * (q - p) for p, q in zip(t, t[1:])] + [1e3 * i, 1e3 * (t[-1] - t[0])])
    got = {}; j, b = ready(())
    for _ in range(6):
        for rec in (0, 1):
            for w in (0, 1):
                o = got.setdefault(('recorded' if rec else 'not recorded') + (', a wait after each part' if w else ''), []); wait(); [j.step(b) for _ in range(2)]
                if rec:
                    with profile(): [one(j, b, w, []) for _ in range(2)]; [one(j, b, w, o) for _ in range(10)]
                else: [one(j, b, w, []) for _ in range(2)]; [one(j, b, w, o) for _ in range(10)]
    R['ms'] = {k: {n: med(v) for n, v in zip(N + ('.item()', 'whole step'), zip(*o))} for k, o in got.items()}
elif part == 'pair':        # where does the gain of the last two repairs come from? A wait put in before or after the fetching of the batch; and both repairs in the slow program
    def mk(v, where=None):
        j = load(v); b = j.endless()
        def step():
            if where == 'before': wait()
            x, y = next(b)
            if where == 'after': wait()
            x, y = x.to(j.device), y.to(j.device); s, l = j.forward(x, y); j.backward(l); j.update(); j.report(s, l, y)
        return step
    P = {'loader and update': mk(('load', 'update')), 'no .item()': mk(('load', 'update', 'item')), 'no .cpu()': mk(('load', 'update', 'cpu')), 'both': mk(FOUR), 'both, a wait before the fetch': mk(FOUR, 'before'), 'both, a wait after the fetch': mk(FOUR, 'after'), 'slow': mk(()), 'slow, both': mk(('item', 'cpu')), 'slow, both, a wait before the fetch': mk(('item', 'cpu'), 'before')}
    [f() for f in P.values() for _ in range(8)]; t = {k: [] for k in P}; rnd = random.Random(1); t0 = time.time()
    while time.time() - t0 < 60:
        o = list(P); rnd.shuffle(o)
        for k in o: wait(); a = clock(); [P[k]() for _ in range(20)]; wait(); t[k].append(50 * (clock() - a))
    R['rounds'] = len(t['both']); R['ms per step'] = {k: med(v) for k, v in t.items()}; R['less than the program it changes, median of the rounds'] = {k: round(statistics.median(a - b for a, b in zip(t['slow' if 'slow' in k else 'loader and update'], v)), 3) for k, v in t.items()}
elif part == 'workers':     # the slow loader: how fast do worker processes deliver when nobody uses the batches, and what does the step cost with them?
    from torch.utils.data import DataLoader
    j = load(('update', 'item', 'cpu'))
    def ep(n):
        d = DataLoader(j.Windows(), batch_size=64, shuffle=True, drop_last=True, num_workers=n, persistent_workers=n > 0); R['batches in an epoch'] = len(d)
        while True: yield from d
    for n in (0, 1, 2, 3):
        b = ep(n); [next(b) for _ in range(19)]; d = []
        for _ in range(3): a = clock(); [next(b) for _ in range(19)]; d.append(1e3 * (clock() - a) / 19)
        t, l = [], []
        def st(l): a = clock(); x, y = next(b); l.append(1e3 * (clock() - a)); x, y = x.to(j.device), y.to(j.device); s, q = j.forward(x, y); j.backward(q); j.update(); j.report(s, q, y)
        [st([]) for _ in range(19)]
        for _ in range(4): wait(); a = clock(); [st(l) for _ in range(19)]; wait(); t.append(1e3 * (clock() - a) / 19)
        R[f'{n} workers'] = {'nobody uses the batches, ms per batch': [round(x, 2) for x in d], 'step': med(t), 'first batch of an epoch': med(l[::19]), 'the others': med([x for i, x in enumerate(l) if i % 19])}; del b
elif part == 'rounds':      # small gains, round by round: ten counted rounds of 20 steps, the versions in turns, every time kept
    V = {'loader and update': ('load', 'update'), 'no .item()': ('load', 'update', 'item'), 'no .cpu()': ('load', 'update', 'cpu'), 'both': FOUR}; P = {k: ready(v) for k, v in V.items()}; t = {k: [] for k in V}; rnd = random.Random(2)
    for i in range(11):
        o = list(V); rnd.shuffle(o)
        for k in o: x = once(*P[k], 20); i and t[k].append(round(x, 3))
    R['ms per step, round after round'] = t; b = t['loader and update']; R['rounds won against loader and update'] = {k: sum(x < y for x, y in zip(v, b)) for k, v in t.items()}
elif part == 'names':       # under which name does the wait stand in the trace? The long calls into CUDA (over 0.3 ms), ten recorded steps of each program; and what AdamW keeps on the CPU
    from torch.profiler import profile
    for v in (('load', 'update'), ('load', 'update', 'item'), FOUR):
        j, b = ready(v)
        with profile() as p: [j.step(b) for _ in range(10)]
        q = {}
        for e in p.events():
            if e.name in ('cudaStreamSynchronize', 'cudaMemcpyAsync') and e.cpu_time_total > 300: q.setdefault(e.name, []).append(round(e.cpu_time_total / 1e3, 2))
        R[' '.join(v)] = q
    s = j.opt.state[next(model_p for model_p in j.model.parameters())]; R['AdamW keeps'] = {k: str(x.device) for k, x in s.items()}
elif part == 'view':        # the exported trace of the slow program as a viewer draws it: three steps, every row of bars; and facts that need the trace: who launched what, matmuls of forward
    T = [e for e in json.load(open(TMP + '/none.json'))['traceEvents'] if e.get('ph') == 'X']; lab = sorted((e['ts'], e['ts'] + e['dur'], e['name']) for e in T if e.get('cat') == 'user_annotation' and e['name'] in ('load', 'forward', 'backward', 'update', 'report'))
    st = [a for a, b, n in lab if n == 'load']; a0, a1 = min(e['ts'] for e in T if e['name'].startswith('ProfilerStep')), max(b for a, b, n in lab); main = next(e['tid'] for e in T if e['name'] == 'load' and e.get('cat') == 'user_annotation')
    def rows(sel):          # nested bars: the depth of a bar is the number of bars around it
        E = sorted((e for e in T if sel(e) and a0 <= e['ts'] < a1), key=lambda e: (e['ts'], -e['dur'])); open_, out = [], []
        for e in E:
            while open_ and open_[-1] <= e['ts']: open_.pop()
            out.append((len(open_), e['ts'], e['ts'] + e['dur'], e['name'])); open_.append(e['ts'] + e['dur'])
        return out
    def thin(rs, eps=.1):  # bars closer than eps ms are joined: they could not be told apart in the drawing
        d = {}
        for k, a, b, n in rs:
            a, b = (a - a0) / 1e3, (b - a0) / 1e3; q = d.setdefault(k, [])
            if q and a - q[-1][1] < eps and (b - a < .15 and q[-1][1] - q[-1][0] < 3 and q[-1][2] == ''): q[-1][1] = max(b, q[-1][1])
            else: q.append([a, b, n if b - a >= .15 else ''])
        return {k: [[round(a, 3), round(b, 3), n[:44]] for a, b, n in v] for k, v in sorted(d.items()) if k < 7}
    cpu = lambda e: e.get('cat') in ('cpu_op', 'user_annotation', 'cuda_runtime', 'cuda_driver')
    R['three steps, ms'] = round((a1 - a0) / 1e3, 4); R['main'] = thin(rows(lambda e: cpu(e) and e['tid'] == main)); R['autograd'] = thin(rows(lambda e: cpu(e) and e['tid'] != main)); R['card'] = thin(rows(lambda e: e.get('cat') in ('kernel', 'gpu_memcpy', 'gpu_memset')))
    L = [e for e in T if 'aunchKernel' in e['name']]; bk = [(a, b) for a, b, n in lab if n == 'backward']; inb = [e for e in L if any(a <= e['ts'] < b for a, b in bk)]; fw = [(a, b) for a, b, n in lab if n == 'forward']
    R['launches'] = len(L); R['in backward'] = len(inb); R['in backward, from the second thread'] = sum(e['tid'] != main for e in inb)
    R['stream 7'] = thin(rows(lambda e: e.get('cat') in ('kernel', 'gpu_memcpy', 'gpu_memset', 'gpu_user_annotation')))     # as the viewer nests it: labels above, kernels below, and in backward, which has no bar of its own, one row higher
    c = {e['args'].get('correlation') for e in L if any(a <= e['ts'] < b for a, b in fw)}; K = [e for e in T if e.get('cat') == 'kernel' and e['args'].get('correlation') in c]; R['forward on the card, ms, three steps'] = {'all': sum(e['dur'] for e in K) / 1e3, 'matmuls': sum(e['dur'] for e in K if 'gemm' in e['name']) / 1e3}
    cb = {e['args'].get('correlation') for e in inb}; K = [e for e in T if e.get('cat') == 'kernel' and e['args'].get('correlation') in cb]; R['backward on the card, ms, three steps'] = sum(e['dur'] for e in K) / 1e3
    for k, f in (('none', 'none'), (' '.join(FOUR), 'update_load_item_cpu')):   # code/busy.py on two exported files; run in a folder outside the repository
        d = f'{TMP}/busy'; os.makedirs(d, exist_ok=True); shutil.copy(f'{TMP}/{f}.json', d + '/step.json'); R.setdefault('busy.py', {})[k] = subprocess.run([sys.executable, '-B', C + '/busy.py'], cwd=d, capture_output=True, text=True, check=True).stdout.rstrip('\n')
    S = [e for e in T if e['name'].startswith('Optimizer.step') and e.get('cat') == 'user_annotation']; ins = {}
    for e in T:
        if cpu(e) and any(e is not s and e['tid'] == s['tid'] and s['ts'] <= e['ts'] and e['ts'] + e['dur'] <= s['ts'] + s['dur'] for s in S): q = ins.setdefault(e['name'], [0, 0.]); q[0] += 1; q[1] += e['dur'] / 1e3
    R['inside AdamW.step: calls, CPU total'] = {k: [n, round(v, 3)] for k, (n, v) in sorted(ins.items(), key=lambda q: -q[1][1])}
    ad = [e for e in T if e['name'] == 'aten::add_' and any(e['tid'] == s['tid'] and s['ts'] <= e['ts'] < s['ts'] + s['dur'] for s in S)]; R['add_ inside AdamW.step that launches nothing'] = sum(not any(l['tid'] == e['tid'] and e['ts'] <= l['ts'] < e['ts'] + e['dur'] for l in L) for e in ad)
    R['cudaStreamSynchronize'] = [[round((e['ts'] - st[0]) / 1e3, 3), round(e['dur'], 1), next((n for a, b, n in lab if a <= e['ts'] < b), '-')] for e in sorted(T, key=lambda e: e['ts']) if e['name'] == 'cudaStreamSynchronize']
R['other card, % busy'] = [busy, smi()]
out = json.load(open(F)) if os.path.exists(F) else {}; out[part] = R; json.dump(out, open(F, 'w'), indent=1); print(json.dumps(R)[:6000])
