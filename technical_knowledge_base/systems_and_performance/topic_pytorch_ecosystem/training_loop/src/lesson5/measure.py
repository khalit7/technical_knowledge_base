"""Everything that lesson 5 prints or counts, run on torch 2.16.0 on the CPU with 4 threads. Writes l5.json.   TMPDIR=<folder> python -B measure.py   (about four minutes)
Every program in code/ is run as a file of its own, in a temporary folder with the book beside it. Its output, and the last error line, are what the page shows.
The sweeps and counts below are this script's own. Files are written, broken and killed in the temporary folder only."""
import copy, ctypes, gc, json, math, os, shutil, signal, subprocess, sys, tempfile, time
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.normpath(H + '/../../../src/world'); sys.path[:0] = [H + '/code', W]
os.environ['CUDA_VISIBLE_DEVICES'] = ''; os.environ['OMP_NUM_THREADS'] = '4'
tmp = tempfile.mkdtemp()
for f in os.listdir(H + '/code'): shutil.copy(f'{H}/code/{f}', tmp) if f.endswith('.py') else None
shutil.copy(W + '/book.txt', tmp); os.chdir(tmp)
import torch, ptw
from alice import TableModel, batch, chars, loss_of
from evaluate import evaluate
from loop import new_run, run_steps
import model as M
torch.set_num_threads(4); assert torch.__version__.startswith('2.16.0'), torch.__version__
D = {'torch': torch.__version__, 'python': sys.version.split()[0]}; r4 = lambda v: round(v, 4); exact = torch.use_deterministic_algorithms

# the programs of the page
def program(name, *args, text=None):
    if text: open(f'{tmp}/{name}.py', 'w').write(text)
    r = subprocess.run([sys.executable, '-B', f'{name}.py', *args], capture_output=True, text=True, cwd=tmp); out = {'out': r.stdout.rstrip('\n')}
    if r.returncode: out['error'] = [ptw.scrub(l).replace('\x1b[1m', '').replace('\x1b[0m', '') for l in r.stderr.strip().split('\n') if not l.startswith('  ') and l]
    return out
src = lambda n: open(f'{H}/code/{n}.py').read()
def swap(t, a, b): assert t.count(a) == 1, (a, t.count(a)); return t.replace(a, b)
D['programs'] = {n: program(n) for n in ('loop', 'puzzle', 'look', 'pieces', 'evaluate', 'twice', 'gift', 'resume')}
t = swap(src('puzzle'), '"gen": gen.get_state()', '"optimiser": optimiser.state_dict()'); t = swap(t, 'gen.set_state(saved["gen"])', 'optimiser.load_state_dict(saved["optimiser"])')
D['programs']['puzzle, second version'] = program('puzzle_b', text=t)
D['train'] = {'no stop': program('train', '1000', 'a.pt')['out'], 'to 500': program('train', '500', 'b.pt')['out'], 'from 500': program('train', '1000', 'b.pt')['out'], 'bytes of the file': os.path.getsize('a.pt')}
# killed without warning in the middle of the run, somewhere after a saved file, and started again: three tries
D['killed'] = []
for k in range(3):
    p = subprocess.Popen([sys.executable, '-B', 'train.py', '1000', f'k{k}.pt'], stdout=subprocess.DEVNULL, cwd=tmp)
    while not os.path.exists(f'k{k}.pt') or torch.load(f'k{k}.pt')['step'] < 250 * (k + 1): time.sleep(.01)
    p.send_signal(signal.SIGKILL); p.wait(); at = torch.load(f'k{k}.pt')['step']; o = program('train', '1000', f'k{k}.pt')['out'].split('\n'); D['killed'].append([at, o[0], o[-1] == D['train']['no stop'].split('\n')[-1]])

exact(True)
# section 1 and 2: one step from the inside, step 500; score 'e' after 'h'; the same update with the memory of 500 steps and with an empty one
model, opt, gen = new_run(); L = run_steps(model, opt, gen, 500); x, y = batch(gen); i, j = chars.index('h'), chars.index('e'); st = opt.state[model.table]
def update(keep):
    m = copy.deepcopy(model); o = torch.optim.AdamW(m.parameters(), lr=.03, weight_decay=0.)
    if keep: o.load_state_dict(copy.deepcopy(opt.state_dict()))
    loss = loss_of(m, x, y); loss.backward(); g = m.table.grad.clone(); o.step(); s = o.state[m.table]; k = s['step'].item()
    return {'loss': loss.item(), 'slope': g[i, j].item(), 'mean': s['exp_avg'][i, j].item(), 'mean, corrected': (s['exp_avg'][i, j] / (1 - .9 ** k)).item(), 'usual size': (s['exp_avg_sq'][i, j] / (1 - .999 ** k)).sqrt().item(), 'count': k, 'after': m.table[i, j].item(), 'move': (m.table - model.table)[i, j].item(), 'loss of the next batch': loss_of(m, *batch(torch.Generator().set_state(gen.get_state()))).item()}, (m.table - model.table).detach(), g
a, da, g = update(True); b, db, _ = update(False); used = g != 0
bins = lambda d: torch.histc(d[used] * 1000, 35, -35, 35).int().tolist()
D['step 500'] = {'score before': model.table[i, j].item(), 'mean before': st['exp_avg'][i, j].item(), 'squares before': st['exp_avg_sq'][i, j].item(), 'kept': a, 'fresh': b, 'scores with a slope': used.sum().item(), 'mean size of the moves': [da[used].abs().mean().item(), db[used].abs().mean().item()], 'histogram of moves x 1000, 35 bins from -35 to 35': [bins(da), bins(db)]}
D['bytes'] = {'table': model.table.nbytes, 'memory': sum(v.nbytes for v in st.values()), 'generator': gen.get_state().nbytes}
D['SGD keeps'] = len(torch.optim.SGD(model.parameters(), lr=.1).state_dict()['state'])
# None or zeros: one more update without any new slope
def idle(zeros):
    m = copy.deepcopy(model); o = torch.optim.AdamW(m.parameters(), lr=.03, weight_decay=0.); o.load_state_dict(copy.deepcopy(opt.state_dict())); loss_of(m, x, y).backward(); o.zero_grad(set_to_none=not zeros); o.step(); d = (m.table - model.table).abs(); return [d[i, j].item(), d.max().item(), (d > 0).sum().item()]
D['no new slope: [e after h, largest, how many moved]'] = {'None': idle(False), 'zeros': idle(True)}

none = g == 0; gone = (model.table - 0).detach(); D['step 500']['no slope'] = {'scores': none.sum().item(), 'rows': none.all(1).sum().item(), 'moved by the memory': (da[none] != 0).sum().item(), 'their mean move': da[none].abs().mean().item(), 'moved by an empty one': (db[none] != 0).sum().item()}
m = copy.deepcopy(model); o = torch.optim.AdamW(m.parameters(), lr=.03, weight_decay=0.); o.load_state_dict(copy.deepcopy(opt.state_dict())); loss_of(m, x, y).backward(); o.zero_grad(set_to_none=False); o.step(); d = (m.table - gone).abs(); w = divmod(d.argmax().item(), 65); s2 = o.state[m.table]
D['largest idle move'] = {'after, next': [chars[w[0]], chars[w[1]]], 'move': d[w].item(), 'mean': abs(s2['exp_avg'][w].item()), 'usual size': (s2['exp_avg_sq'][w].item() / (1 - .999 ** 501)) ** .5}
D['first move for a slope of'] = {}
for v in (.004615, 1e-8):
    p = torch.nn.Parameter(torch.zeros(1, dtype=torch.float64)); o = torch.optim.AdamW([p], lr=.03, weight_decay=0.); p.grad = torch.full((1,), v, dtype=torch.float64); o.step(); D['first move for a slope of'][str(v)] = p.item()

# section 3: other orders, five series of batches each, 1,000 steps
D['orders'] = {}
for name, order in {'batch forward backward update clear': 'fbuc', 'clear forward backward update': 'cfbu', 'forward backward clear update': 'fbcu', 'forward update backward clear': 'fubc', 'forward update clear backward': 'fucb', 'forward backward update': 'fbu'}.items():
    rows = []
    for seed in range(5):
        m, o, _ = new_run(); q = torch.Generator().manual_seed(seed); l = []
        for _ in range(1000):
            for c in order:
                if c == 'f': loss = loss_of(m, *batch(q)); l.append(loss.item())
                elif c == 'b': loss.backward()
                elif c == 'u': o.step()
                else: o.zero_grad()
        rows.append({'validation': evaluate(m), 'last loss': l[-1]})
    D['orders'][name] = rows

# section 5: one trained table, 1,000 other batches of the training text
model, opt, gen = new_run(); run_steps(model, opt, gen, 1000); q = torch.Generator().manual_seed(1)
with torch.no_grad(): one = [loss_of(model, *batch(q)).item() for _ in range(1000)]
D['single batches'] = {'first five': [r4(v) for v in one[:5]], 'lowest': min(one), 'highest': max(one), 'mean': sum(one) / 1000, 'validation': evaluate(model)}

# section 7: through a real file, each piece left out in turn; steps 500 to 999
model, opt, gen = new_run(); run_steps(model, opt, gen, 500)
torch.save({'model': model.state_dict(), 'optimiser': opt.state_dict(), 'gen': gen.get_state(), 'step': 500}, 'all.pt'); D['bytes']['file'] = os.path.getsize('all.pt'); straight = run_steps(model, opt, gen, 500); final = model.table.detach().clone()
D['left out'] = {'no stop': {'losses': [r4(straight[k]) for k in (0, 1, 2, 499)], 'validation': evaluate(model)}}
for out in ('nothing', 'model', 'optimiser', 'gen', 'step'):
    m, o, q = new_run(); s = torch.load('all.pt'); first = s['step'] if out != 'step' else 0
    if out != 'model': m.load_state_dict(s['model'])
    if out != 'optimiser': o.load_state_dict(s['optimiser'])
    if out != 'gen': q.set_state(s['gen'])
    l = run_steps(m, o, q, 1000 - first); D['left out'][out] = {'losses': [r4(l[k]) for k in (0, 1, 2, 499)], 'first step that differs': next((500 + k for k in range(500) if l[k] != straight[k]), None), 'steps made after the stop': len(l), 'validation': evaluate(m), 'table equal': torch.equal(m.table, final)}
o = torch.optim.AdamW(TableModel().parameters(), lr=.001); o.load_state_dict(torch.load('all.pt')['optimiser']); D['step size after loading into an optimiser made with 0.001'] = o.param_groups[0]['lr']
# a crash in the middle of writing: the program ends itself after half of the bytes
CRASH = '''import os, sys, torch
class Half:
    def __init__(self, path, left): self.f, self.left = open(path, "wb"), left
    def write(self, b):
        b = bytes(b)
        if len(b) >= self.left: self.f.write(b[:self.left]); self.f.flush(); os._exit(1)
        self.left -= len(b); return self.f.write(b)
    def flush(self): self.f.flush()
torch.save(torch.load("all.pt"), Half(sys.argv[1], int(sys.argv[2])))'''
def opens(p):
    try: return 'step ' + str(torch.load(p)['step'])
    except Exception as e: return type(e).__name__ + ': ' + ptw.scrub(str(e))
half = str(D['bytes']['file'] // 2); shutil.copy('all.pt', 'one.pt'); program('crash', 'one.pt', half, text=CRASH); shutil.copy('all.pt', 'two.pt'); program('crash', 'two.pt.new', half)
D['crash'] = {'written over the old file': [os.path.getsize('one.pt'), opens('one.pt')], 'written beside it': [os.path.getsize('two.pt'), opens('two.pt'), os.path.getsize('two.pt.new')]}
torch.save({'step': 500, 'big': torch.zeros(300, 300)}, 'big.pt'); q = os.path.getsize('big.pt'); os.truncate('big.pt', q // 2); D['crash']['a file of ' + str(q) + ' bytes, cut in half'] = opens('big.pt')

# section 4: bytes that a list of losses holds (memory in use as the C library counts it), per step
class Info(ctypes.Structure): _fields_ = [(n, ctypes.c_size_t) for n in 'arena ordblks smblks hblks hblkhd usmblks fsmblks uordblks fordblks keepcost'.split()]
lib = ctypes.CDLL(None); lib.mallinfo2.restype = Info
def in_use(): gc.collect(); m = lib.mallinfo2(); return m.uordblks + m.hblkhd
exact(False); cfg = M.GPTConfig()
def table_run(): m, o, q = new_run(); return o, lambda s: loss_of(m, *batch(q))
def gpt_run(): m = M.make_model(cfg); o = M.make_optimizer(m); return o, lambda s: m(*M.get_batch(cfg, s))[1]
D['kept per step'] = {}
for name, make, n in (('table', table_run, 500), ('small GPT', gpt_run, 20)):
    for mode in ('item', 'after backward', 'without backward'):
        o, forward = make(); keep = [None] * n
        for s in range(-3, n):
            if s == 0: loss = None; start = in_use()
            loss = forward(s + 3)
            if mode != 'without backward': loss.backward(); o.step(); o.zero_grad()
            if s >= 0: keep[s] = loss.item() if mode == 'item' else loss
        del loss; D['kept per step'][f'{name}, {mode}'] = round((in_use() - start) / n)
g = M.make_model(cfg); o = M.make_optimizer(g); M.train_step(g, o, *M.get_batch(cfg, 0)); S = o.state_dict()['state'].values()
D['small GPT'] = {'parameters': ptw.count_params(g), 'bytes': ptw.count_bytes(g.parameters()), 'memory': sum(v.nbytes for s in S for v in s.values()), 'of it the counts': sum(s['step'].nbytes for s in S), 'tensors': len(S)}

# section 6: the same run twice; other numbers of threads
def tab(threads, flag, steps=1000): torch.set_num_threads(threads); exact(flag); m, o, q = new_run(); l = run_steps(m, o, q, steps); return l, m.table.detach().clone()
def gpt(threads, flag, steps=100):
    torch.set_num_threads(threads); exact(flag); m = M.make_model(cfg); o = M.make_optimizer(m); l = [M.train_step(m, o, *M.get_batch(cfg, s)).item() for s in range(steps)]; return l, torch.cat([p.detach().flatten() for p in m.parameters()])
def gap(a, b): d = [k for k, (p, q) in enumerate(zip(a[0], b[0])) if p != q]; return {'equal': a[0] == b[0] and torch.equal(a[1], b[1]), 'losses that differ': len(d), 'first': d[0] if d else None, 'first in 4 decimals': next((k for k, (p, q) in enumerate(zip(a[0], b[0])) if f'{p:.4f}' != f'{q:.4f}'), None), 'largest difference of a parameter': (a[1] - b[1]).abs().max().item()}
R = {}; ref = tab(4, False); R['table, 4 threads, 8 more times'] = [gap(ref, tab(4, False)) for _ in range(8)]
one = tab(1, False); R['table, 1 thread, 3 more times'] = [gap(one, tab(1, False)) for _ in range(3)]; det = tab(4, True); R['table, 4 threads, exact, 3 more times'] = [gap(det, tab(4, True)) for _ in range(3)]; R['table, exact, 1 against 4 threads'] = gap(tab(1, True), det)
R['table, exact, 2 against 4 threads'] = gap(tab(2, True), det); g4 = gpt(4, False); R['small GPT, 4 threads, 2 more times'] = [gap(g4, gpt(4, False)) for _ in range(2)]; R['small GPT, 4 threads, exact against not'] = gap(g4, gpt(4, True)); R['small GPT, exact, 1 against 4 threads'] = gap(gpt(1, True), gpt(4, True)); D['repeat'] = R
class Looked(torch.nn.Module):   # the same table inside nn.Embedding
    def __init__(self): super().__init__(); self.rows = torch.nn.Embedding(65, 65); torch.nn.init.zeros_(self.rows.weight)
    def forward(self, x): return self.rows(x)
def looked(): torch.set_num_threads(4); exact(False); m = Looked(); o = torch.optim.AdamW(m.parameters(), lr=.03, weight_decay=0.); l = run_steps(m, o, torch.Generator().manual_seed(0), 1000); return l, m.rows.weight.detach().clone()
e = looked(); D['repeat']['table in nn.Embedding, 4 threads, 8 more times'] = [gap(e, looked()) for _ in range(8)]
torch.set_num_threads(4); exact(False); D['order of adding'] = [.1 + .2 + .3, .1 + (.2 + .3)]

# section 5: the small GPT on the first page, watched on that page and on later ones (the world's windows)
page, text = ptw.first_page(), ''.join(ptw.book()); later = text[len(page):]; cut = lambda t, n: torch.tensor([M.encode(t[k:k + 65]) for k in range(0, n, 65) if len(t[k:k + 65]) == 65 and all(c in M.STOI for c in t[k:k + 65])])
P, Q = cut(page, 1329 - 65), cut(later, 40000); g = M.make_model(cfg); o = M.make_optimizer(g); C = []
@torch.no_grad()
def look(t): return r4(g(t[:, :-1], t[:, 1:].contiguous())[1].item())
for s in range(301):
    if s % 10 == 0: C.append([s, look(P), look(Q)])
    if s < 300: M.train_step(g, o, *M.get_batch(cfg, s))
D['curve'] = C; D['windows'] = [len(P), len(Q)]

# Advanced: pieces, clipping and their numbers on the small GPT
g = M.make_model(cfg); norm = lambda: torch.sqrt(sum((p.grad ** 2).sum() for p in g.parameters())).item(); X, Y = M.get_batch(cfg, 0); g(X, Y)[1].backward(); whole = norm(); keep = [p.grad.clone() for p in g.parameters()]; g.zero_grad()
for a, b in zip(X.chunk(4), Y.chunk(4)): (g(a, b)[1] / 4).backward()
pieces = norm(); far = max((p.grad - k).abs().max().item() for p, k in zip(g.parameters(), keep)); g.zero_grad()
for a, b in zip(X.chunk(4), Y.chunk(4)): g(a, b)[1].backward()
undivided = norm(); g.zero_grad(); g(X, Y)[1].backward(); said = torch.nn.utils.clip_grad_norm_(g.parameters(), .5).item(); D['clip'] = {'whole': whole, 'four pieces': pieces, 'largest difference': far, 'not divided': undivided, 'clip_grad_norm_ returns': said, 'after clipping to 0.5': norm()}
# Advanced: what the optimiser's state goes by, other generators, another device
import random, numpy
def pair(): return torch.nn.Parameter(torch.ones(3)), torch.nn.Parameter(torch.ones(3))
u, v = pair(); o = torch.optim.AdamW([u, v]); (u.sum() * 1 + v.sum() * 5).backward(); o.step(); S = o.state_dict(); u2, v2 = pair(); o = torch.optim.AdamW([v2, u2]); o.load_state_dict(S)
D['given in another order, the memory of the first goes to'] = {'first tensor, before': r4(S['state'][0]['exp_avg'][0].item()), 'second tensor, after loading': r4(o.state[v2]['exp_avg'][0].item())}
D['named_parameters adds'] = sorted(set(torch.optim.AdamW(TableModel().named_parameters()).state_dict()['param_groups'][0]) - set(torch.optim.AdamW(TableModel().parameters()).state_dict()['param_groups'][0]))
m = TableModel(); o = torch.optim.AdamW(m.parameters(), lr=.03); xy = batch(torch.Generator().manual_seed(0)); loss_of(m, *xy).backward(); o.step(); o.zero_grad(); m.to(torch.float64); loss_of(m, *xy).backward()
try: o.step(); moved = None
except Exception as err: moved = f'{type(err).__name__}: {err}'
D['AdamW after model.to(float64), its next step'] = moved; o.load_state_dict(o.state_dict()); o.step(); D['after loading its own state again'] = str(o.state[m.table]['exp_avg'].dtype)
def draws(): torch.manual_seed(0); return torch.rand(1).item(), random.random(), numpy.random.rand()
a, b = draws(), draws(); D['equal after torch.manual_seed(0) twice: torch, random, numpy'] = [p == q for p, q in zip(a, b)]
shutil.rmtree(tmp); json.dump(D, open(H + '/l5.json', 'w'), indent=1); print(json.dumps({k: v for k, v in D.items() if k != 'curve'}, indent=1))
