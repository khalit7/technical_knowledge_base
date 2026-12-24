"""The CPU half of lesson 14: programs that need no graphics card, the course's f10, and what single operations give. Writes cpu.json. About 1 minute.
usage: python -B lesson14/on_cpu.py     needs src/world, src/world/stages and src/model on PYTHONPATH"""
import json, os, shutil, subprocess, sys, tempfile
import torch, torch.nn.functional as F
torch.set_num_threads(4)
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(H + '/../../..'); sys.path.insert(0, H); out = {'torch': torch.__version__}
f32, b16, f16 = torch.float32, torch.bfloat16, torch.float16
with tempfile.TemporaryDirectory() as d:
    for f in ('alice', 'evaluate', 'loop'): shutil.copy(f'{T}/training_loop/src/lesson5/code/{f}.py', d)
    shutil.copy(T + '/src/world/book.txt', d)
    for f in ('bits', 'small', 'stored', 'show_types'): shutil.copy(f'{H}/code/{f}.py', d)
    run = lambda *a: (lambda r: r.stdout.rstrip('\n') if r.returncode == 0 else sys.exit(r.stderr))(subprocess.run([sys.executable, '-B', *a], cwd=d, capture_output=True, text=True))
    out['programs'] = {'bits': run('bits.py'), 'small': run('small.py'), 'stored': run('stored.py'), 'show_types cpu': run('show_types.py', 'cpu'), 'f10': run(T + '/src/world/failures/f10_fp16_slopes.py')}
from ops import table
out['types'] = table('cpu')
view = lambda bits, dt: torch.tensor([bits], dtype=torch.int16).view(dt).item()
one = {n: torch.ones((), dtype=d) for n, d in (('float32', f32), ('bfloat16', b16), ('float16', f16))}
out['formats'] = {n: {'largest': torch.finfo(o.dtype).max, 'next above 1': torch.nextafter(o, o * 2).item(), 'next below 1': torch.nextafter(o, o * 0).item(), 'bytes': o.element_size()} for n, o in one.items()}
out['smallest above 0'] = {'float16': view(1, f16), 'bfloat16': view(1, b16), 'float32': torch.tensor([1], dtype=torch.int32).view(f32).item()}
out['float16 of'] = {v: torch.tensor(float(v), dtype=f16).item() for v in ('2.98e-8', '2.99e-8', '5e-8', '1e-8', '65504', '65519', '65520')}
import stage4_loop as s4
def train(stored, computed, seed, lr=.003, only_table=False, steps=1000):          # stored.py with other seeds; only_table: the optimiser's memory stays in float32
    t = torch.zeros(65, 65, dtype=stored, requires_grad=True); gen = torch.Generator().manual_seed(seed); opt = torch.optim.AdamW([t], lr=lr, weight_decay=0.); H1 = {}
    for s in range(steps):
        x, y = s4.batch(gen); F.cross_entropy(t.to(computed)[x].float().reshape(-1, 65), y.reshape(-1)).backward(); opt.step(); opt.zero_grad()
        if only_table:
            with torch.no_grad(): t.copy_(t.to(b16))
        H1[s + 1] = t.max().item()
    n = (len(s4.val_ids) - 1) // 64 * 64
    with torch.no_grad(): v = F.cross_entropy(t.float()[s4.val_ids[:n]], s4.val_ids[1:n + 1]).item()
    return {'loss': v, 'largest': t.max().item(), 'scores at 1 or -1': (t.abs() == 1).sum().item(), 'first step with largest 1': next((k for k, m in H1.items() if m >= 1), None), 'largest by step': [[k, H1[k]] for k in range(20, steps + 1, 20)]}
out['stored, seeds 0 to 2'] = {k: [train(*a, s) for s in range(3)] for k, a in (('32, 32', (f32, f32)), ('32, 16', (f32, b16)), ('16, 16', (b16, b16)))}
out['only the table in bfloat16'] = [train(f32, b16, s, only_table=True) for s in range(3)]
out['step size 0.03'] = {k: [train(*a, s, lr=.03)['loss'] for s in range(3)] for k, a in (('32, 32', (f32, f32)), ('16, 16', (b16, b16)))}
t = torch.zeros(65, 65, dtype=f16, requires_grad=True); opt = torch.optim.AdamW([t], lr=.03, weight_decay=0.); x, y = s4.batch(torch.Generator().manual_seed(0)); F.cross_entropy(t[x].float().reshape(-1, 65), y.reshape(-1)).backward(); g = t.grad.clone(); opt.step(); q = opt.state[t]['exp_avg_sq']
out['AdamW on a float16 table, first update'] = {'0.00000001 in float16': torch.tensor(1e-8, dtype=f16).item(), 'slopes 0, not 0': [(g == 0).sum().item(), (g != 0).sum().item()], 'mean of squares 0 though the slope is not': ((q == 0) & (g != 0)).sum().item(), 'nan, inf in the table': [t.isnan().sum().item(), t.isinf().sum().item()]}
def says(f):
    try: f(); return 'no error'
    except Exception as ex: return type(ex).__name__ + ': ' + str(ex)
def scaler(dt, clip_twice):
    p = torch.ones(2, dtype=dt, requires_grad=True); o = torch.optim.SGD([p], lr=.1); sc = torch.amp.GradScaler('cpu'); sc.scale((p * 2).sum()).backward(); sc.unscale_(o)
    if clip_twice: sc.unscale_(o)
with torch.autocast('cpu', dtype=b16):
    a = torch.rand(2, 2); m1 = (a @ a).dtype
    with torch.autocast('cpu', enabled=False): m2 = (a @ a).dtype
    put = torch.zeros(2, 2); m3 = torch.mm(a, a, out=put).dtype
out['messages'] = {'unscale_ twice': says(lambda: scaler(f32, True)), 'float16 parameters': says(lambda: scaler(f16, False)), 'inside, switched off inside, with out=': [str(m1), str(m2), str(m3)]}
json.dump(out, open(H + '/cpu.json', 'w'), indent=1); print(json.dumps({k: v for k, v in out.items() if k not in ('types',)}, indent=1)[:200000].replace('\n    ', ' ')[:6000])
