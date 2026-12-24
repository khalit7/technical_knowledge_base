"""Measurements of lesson 14 on one graphics card, in parts of under 100 s; each writes its key into card.json.
usage: python -B lesson14/on_card.py <part> [width]     parts: programs, loops, still, whole, lost, skip, types, order, inner, seeds W, speed W, curves, compare, extra, pure, inside
Needs ../../src/model and ../../src/world on PYTHONPATH."""
import json, os, statistics, subprocess, sys, time
import torch, torch.nn.functional as F
from torch.utils._python_dispatch import TorchDispatchMode
from model import GPTConfig, get_batch, make_model, make_optimizer
H = os.path.dirname(os.path.abspath(__file__)); part = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 0
f32, b16, f16 = torch.float32, torch.bfloat16, torch.float16
CFG = lambda w, seed=0: GPTConfig(seed=seed) if w == 256 else GPTConfig(d_model=w, n_head=w // 64, batch_size=64, seed=seed)
MODES = {'float32': (None, 0, 0), 'float32, TF32': (None, 0, 1), 'bfloat16': (b16, 0, 0), 'float16 and scaler': (f16, 'gs', 0), 'float16': (f16, 0, 0), 'float16, loss x 1024': (f16, 1024, 0)}
def save(key, v):
    p = H + '/card.json'; d = json.load(open(p)) if os.path.exists(p) else {}; d[key] = v; d['env'] = {'torch': torch.__version__, 'card': torch.cuda.get_device_name(0)}
    json.dump(d, open(p, 'w'), indent=1); print(key, json.dumps(v)[:3000], flush=True)
def run(prog, *a):
    r = subprocess.run([sys.executable, '-B', H + f'/code/{prog}.py', *a], capture_output=True, text=True, env=dict(os.environ, PYTHONWARNINGS='ignore')); assert r.returncode == 0, r.stderr[-800:]; return r.stdout.rstrip('\n')
def forward(m, x, y, dtype):
    with torch.autocast('cuda', dtype=dtype or b16, enabled=dtype is not None): return m(x, y)
def slopes(m, x, y, dtype, S=1.):
    m.zero_grad(); (forward(m, x, y, dtype)[1] * S).backward(); g = {n: p.grad / S for n, p in m.named_parameters()}; m.zero_grad(); return g
def setup(mode, cfg):
    d, S, tf = MODES[mode]; torch.set_float32_matmul_precision('high' if tf else 'highest'); m = make_model(cfg, 'cuda'); return m, make_optimizer(m), d, S, torch.amp.GradScaler('cuda', enabled=S == 'gs')
def step(m, opt, d, S, sc, x, y):
    loss = forward(m, x, y, d)[1]
    if S == 'gs': sc.scale(loss).backward(); sc.step(opt); sc.update()
    else:
        (loss * S if S else loss).backward()
        if S: torch._foreach_div_([p.grad for p in m.parameters()], S)
        opt.step()
    opt.zero_grad(); return loss.detach()
mean = lambda L: round(sum(l.item() for l in L) / len(L), 4)

if part == 'programs':
    save('programs', {' '.join(a): run(*a) for a in (('puzzle', 'bfloat16'), ('puzzle', 'float16'), ('before_after',), ('show_types', 'cuda'), ('square',), ('whole_model', 'float16'), ('whole_model', 'bfloat16'), ('scaled_loop', 'float16'), ('scaled_loop', 'bfloat16'))})
elif part == 'loops':                    # scaled_loop.py alone again, both types
    d = json.load(open(H + '/card.json'))['programs']; d.update({f'scaled_loop {t}': run('scaled_loop', t) for t in ('float16', 'bfloat16')}); save('programs', d); print(d['scaled_loop float16'], d['scaled_loop bfloat16'])
elif part == 'still':                    # the parameters that a good step of the scaler left alone (section 5's table): their slope and value
    m, opt, d, S, sc = setup('float16 and scaler', CFG(1024)); out = []
    for s in range(4):
        x, y = get_batch(m.cfg, s, 'cuda'); b = [p.detach().clone() for p in m.parameters()]; sc.scale(forward(m, x, y, f16)[1]).backward(); sc.unscale_(opt); g = [p.grad.clone() for p in m.parameters()]; sc.step(opt); sc.update(); opt.zero_grad()
        if s != 1: out.append([s, [[n, v.item(), w.item()] for (n, p), q, h in zip(m.named_parameters(), b, g) for i in [p == q] if i.any() for v, w in zip(q[i], h[i])][:20]])
    for r in out: print(r)
    r = [[s, n, v, w] for s, L_ in out for n, v, w in L_]; save('still', r)
elif part == 'lost':                     # the run of puzzle.py in float16; at some steps the slopes of the same parameters and batch in float32 beside it
    m, opt, d, S, sc = setup('float16', CFG(1024)); out = {}
    for s in range(300):
        x, y = get_batch(m.cfg, s, 'cuda')
        if s in (0, 10, 50, 100, 200, 299):
            a = slopes(m, x, y, None); r = {'slopes not 0 in float32': sum((v != 0).sum().item() for v in a.values())}; rise = lambda v: sum(v)
            for k, dt, sc_ in (('float16', f16, 1.), ('float16, loss x 1024', f16, 1024.), ('bfloat16', b16, 1.)):
                b = slopes(m, x, y, dt, sc_); L = {n: ((b[n] == 0) & (a[n] != 0)).sum().item() for n in a}; r[k] = sum(L.values())
                if k == 'float16':
                    q = [n for n in a if 'qkv.weight' in n]; r['queries and keys: lost, all'] = [sum(((b[n] == 0) & (a[n] != 0))[:2048].sum().item() for n in q), 4 * 2048 * 1024]; r['values: lost, all'] = [sum(((b[n] == 0) & (a[n] != 0))[2048:].sum().item() for n in q), 4 * 1024 * 1024]
                    z = torch.cat([a[n][(b[n] == 0) & (a[n] != 0)].abs() for n in a]); r['size of the lost ones, float32: median, largest'] = [z.median().item(), z.max().item()]
            r['median size of all, float32'] = torch.cat([v.abs().flatten()[::16] for v in a.values()]).median().item(); out[s] = r
        step(m, opt, d, S, sc, x, y)
    save('lost', out)
elif part == 'skip':                     # which steps does the scaler skip, and does the skipped one leave the parameters alone?
    m, opt, d, S, sc = setup('float16 and scaler', CFG(1024)); out = []
    for s in range(4):
        x, y = get_batch(m.cfg, s, 'cuda'); before = [p.detach().clone() for p in m.parameters()]; sc.scale(forward(m, x, y, f16)[1]).backward(); g = [p.grad for p in m.parameters()]
        bad = sum((~v.isfinite()).sum().item() for v in g); scale = sc.get_scale(); st = opt.state[next(m.parameters())].get('step', torch.tensor(0.)); st = float(st); sc.step(opt); sc.update()
        out.append({'step': s, 'scale': scale, 'slopes inf or nan': bad, 'parameters that changed': sum((p != q).sum().item() for p, q in zip(m.parameters(), before)), "optimiser's count before, after": [st, float(opt.state[next(m.parameters())].get('step', 0.))], 'next scale': sc.get_scale()}); opt.zero_grad()
    save('skip', out)
    m, opt, d, S, sc = setup('float16 and scaler', CFG(256)); ch = []; old = 65536.; B = [get_batch(m.cfg, s, 'cuda') for s in range(300)]
    for s in range(9000):
        step(m, opt, d, S, sc, *B[s % 300]); new = sc.get_scale()
        if new != old: ch.append([s, old, new]); old = new
    save('scale over 9,000 steps, small GPT', {'changes': ch, 'state_dict': sc.state_dict()})
elif part == 'types':
    from ops import table; save('types', table('cuda'))
elif part == 'order':                    # clip before the division, and after
    out = {}; cfg = CFG(1024)
    for name, right in (('divide, clip', 1), ('clip, divide', 0)):
        m = make_model(cfg, 'cuda'); opt = make_optimizer(m); sc = torch.amp.GradScaler('cuda', init_scale=2. ** 15); L, first = [], None
        for s in range(300):
            loss = forward(m, *get_batch(cfg, s, 'cuda'), f16)[1]; sc.scale(loss).backward(); size = lambda: torch.stack([p.grad.norm() for p in m.parameters()]).norm().item()
            if right: sc.unscale_(opt)
            told = torch.nn.utils.clip_grad_norm_(m.parameters(), 1.)
            if not right: sc.unscale_(opt)
            if s == 0: first = {'norm that clip_grad_norm_ returns': told.item(), 'norm that the optimiser gets': size()}
            sc.step(opt); sc.update(); opt.zero_grad(); L.append(loss.detach())
        out[name] = dict(first, **{'mean loss of the last 50': mean(L[-50:])})
    save('order', out)
elif part == 'inner':                    # the loss: which dtype does cross_entropy calculate in, and what does it cost?
    seen = []
    class Seen(TorchDispatchMode):
        def __torch_dispatch__(self, func, types, args=(), kwargs=None):
            r = func(*args, **(kwargs or {})); q = r[0] if isinstance(r, tuple) else r; seen.append([str(func), str(q.dtype)]); return r
    m, opt, d, S, sc = setup('bfloat16', CFG(1024)); [step(m, opt, d, S, sc, *get_batch(m.cfg, s, 'cuda')) for s in range(300)]; x, y = get_batch(m.cfg, 300, 'cuda'); out = {}
    for name, dt in (('bfloat16', b16), ('float16', f16)):
        with torch.no_grad(), torch.autocast('cuda', dtype=dt):
            scores = m(x)[0].view(-1, 43); t = y.view(-1); exact = F.cross_entropy(scores.double(), t).item(); r = {}
            for k, fn in (('F.cross_entropy(scores, y)', lambda: F.cross_entropy(scores, t)), ('F.cross_entropy(scores.float(), y)', lambda: F.cross_entropy(scores.float(), t)), ('F.nll_loss(F.log_softmax(scores, 1), y)', lambda: F.nll_loss(F.log_softmax(scores, 1), t))):
                seen.clear()
                with Seen(): v = fn()
                r[k] = {'loss': v.item(), 'operators': list(seen)}
            with torch.autocast('cuda', enabled=False): v = F.cross_entropy(scores, t)
            r['outside autocast'] = {'loss': v.item(), 'dtype': str(v.dtype)}; r['float64'] = exact; r['scores'] = str(scores.dtype)
        out[name] = r
    save('inner', out)
elif part == 'seeds':
    d0 = json.load(open(H + '/card.json')) if os.path.exists(H + '/card.json') else {}; out = d0.get(f'seeds {W}', {})
    for mode in ([list(MODES)[int(i)] for i in sys.argv[3]] if len(sys.argv) > 3 else MODES):
        out[mode] = []
        for seed in range(4): a = setup(mode, CFG(W, seed)); L = [step(*a, *get_batch(a[0].cfg, s, 'cuda')) for s in range(300)]; out[mode].append(mean(L[-50:])); del a
    save(f'seeds {W}', out)
elif part == 'extra':                    # single claims of the Advanced tab
    a = torch.rand(4, 8, device='cuda'); r = {}
    with torch.autocast('cuda', dtype=f16):
        r['softmax with dtype=float16'] = str(a.softmax(-1, dtype=f16).dtype); r['mm with out='] = str(torch.mm(a, a.T, out=torch.zeros(4, 4, device='cuda')).dtype)
        try: F.binary_cross_entropy(a, a); r['binary_cross_entropy'] = 'no error'
        except Exception as ex: r['binary_cross_entropy'] = type(ex).__name__ + ': ' + str(ex)[:200]
        r['binary_cross_entropy_with_logits'] = str(F.binary_cross_entropy_with_logits(a, a).dtype)
    m = make_model(CFG(256), 'cuda').half(); sc = torch.amp.GradScaler('cuda'); o = make_optimizer(m); sc.scale(m(*get_batch(m.cfg, 0, 'cuda'))[1]).backward()
    try: sc.step(o); r['half and scaler'] = 'no error'
    except Exception as ex: r['half and scaler'] = type(ex).__name__ + ': ' + str(ex)
    save('extra', r)
elif part == 'pure':                     # the wide model stored in bfloat16, no autocast, against float32 (key 'seeds 1024')
    out = []
    for seed in range(4):
        m = make_model(CFG(1024, seed), 'cuda').to(b16); o = make_optimizer(m); L = []
        for s in range(300): l = m(*get_batch(m.cfg, s, 'cuda'))[1]; l.backward(); o.step(); o.zero_grad(); L.append(l.detach())
        out.append(mean(L[-50:])); del m, o
    save('stored in bfloat16, 1024', out)
elif part == 'inside':                   # backward() inside the autocast block: are the slopes the same?
    r = {}
    for name, d in (('bfloat16', b16), ('float16', f16)):
        m = make_model(CFG(256), 'cuda'); x, y = get_batch(m.cfg, 0, 'cuda'); g = []; ops = []
        class Count(TorchDispatchMode):
            def __torch_dispatch__(self, func, types, args=(), kwargs=None): ops[-1][str(func)] = ops[-1].get(str(func), 0) + 1; return func(*args, **(kwargs or {}))
        for inside in (False, True):
            m.zero_grad(); ops.append({})
            with torch.autocast('cuda', dtype=d):
                loss = m(x, y)[1]
                if inside:
                    with Count(): loss.backward()
            if not inside:
                with Count(): loss.backward()
            g.append(torch.cat([p.grad.flatten() for p in m.parameters()]))
        r[name] = {'slopes that differ': (g[0] != g[1]).sum().item(), 'of': g[0].numel(), 'largest difference': (g[0] - g[1]).abs().max().item(), 'operator calls outside, inside': [sum(o.values()) for o in ops], 'conversions': [o.get('aten._to_copy.default', 0) for o in ops]}
    save('inside', r)
elif part == 'compare': save('compare', run('compare'))
elif part == 'curves':                   # the losses behind the figure, seed 0: means of 5 steps
    out = {}
    for mode in ('bfloat16', 'float16', 'float16 and scaler'): a = setup(mode, CFG(1024)); L = [step(*a, *get_batch(a[0].cfg, s, 'cuda')) for s in range(300)]; out[mode] = [mean(L[i:i + 5]) for i in range(0, 300, 5)]; del a
    save('curves', out)
elif part == 'speed':                    # 5 rounds, in each round every mode once: 5 steps to warm up, then 20 steps timed as one piece
    R = {k: [] for k in list(MODES)[:5]}; peak = {}; cfg = CFG(W); B = [get_batch(cfg, s, 'cuda') for s in range(25)]; n = 100 if W == 256 else 20
    other = subprocess.run(['nvidia-smi', '-i', '1', '--query-gpu=utilization.gpu', '--format=csv,noheader'], capture_output=True, text=True).stdout.strip()
    for r in range(5):
        for k in R:
            a = setup(k, cfg); [step(*a, *B[s]) for s in range(5)]; torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats(); t = time.perf_counter()
            for s in range(n): step(*a, *B[s % 25])
            torch.cuda.synchronize(); R[k].append(1000 * (time.perf_counter() - t) / n); peak[k] = torch.cuda.max_memory_allocated(); del a
    save(f'speed {W}', {'parameters': sum(p.numel() for p in make_model(cfg).parameters()), 'steps timed': n, 'card 1 during the run': other, 'ms a step: median, lowest, highest of 5 rounds': {k: [round(q, 3) for q in (statistics.median(v), min(v), max(v))] for k, v in R.items()}, 'peak bytes': peak})
