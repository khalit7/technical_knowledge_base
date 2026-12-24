"""Everything that lesson 3 prints or counts, run on torch 2.16.0 on the CPU. Writes l3.json.   python -B measure.py   (about two minutes)
Every program in code/ is run as a file of its own, in a temporary folder with hand.py, lesson 0's batches.py and the page of the book beside it.
Its output, and the last line of its error, are what the page shows. The counts and sweeps below are this script's own."""
import json, os, shutil, subprocess, sys, tempfile, warnings
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.normpath(H + '/../../../src/world'); sys.path.insert(0, W)
os.environ['CUDA_VISIBLE_DEVICES'] = ''; os.environ['OMP_NUM_THREADS'] = '4'
import numpy as np, torch, torch.nn.functional as F, ptw
sys.path.insert(0, H + '/code'); import hand
from hand import x, y, new_table, loss_of
torch.set_num_threads(4); assert torch.__version__.startswith('2.16.0'), torch.__version__
D = {'torch': torch.__version__, 'numpy': np.__version__, 'python': sys.version.split()[0]}

tmp = tempfile.mkdtemp()
for f in os.listdir(H + '/code'): shutil.copy(f'{H}/code/{f}', tmp) if f.endswith('.py') else None
shutil.copy(W + '/../lesson0/batches.py', tmp); shutil.copy(W + '/../model/data.txt', tmp + '/alice.txt')
def program(name, text=None):
    f = f'{tmp}/{name}.py'
    if text: open(f, 'w').write(text)
    r = subprocess.run([sys.executable, '-B', f], capture_output=True, text=True, cwd=tmp); lines = [ptw.scrub(l) for l in r.stderr.strip().split('\n') if l and not l.startswith(' ')]
    out = {'out': r.stdout.rstrip('\n')}
    if r.returncode: out['error'] = next(l for l in lines if l.split(':')[0].endswith('Error'))
    warn = [l.split('Warning: ', 1)[1] for l in lines if 'Warning: ' in l]
    if warn: out['warning'] = warn[0]
    return out
D['programs'] = {f[:-3]: program(f[:-3]) for f in sorted(os.listdir(H + '/code')) if f.endswith('.py') and f != 'hand.py'}
t = open(H + '/code/train.py').read(); cut = [l for l in t.split('\n') if 'table.grad = None' in l]; assert len(cut) == 1
D['programs']['train, line removed'] = program('train_b', t.replace(cut[0] + '\n', ''))
D['programs']['step, new tensor'] = program('step_new', open(H + '/code/step_right.py').read().replace('    with torch.no_grad():             # from here: do not record\n        table -= 4 * table.grad       # the update\n    table.grad = None                 # clear\n', '    table = table - 4 * table.grad\n'))
D['programs']['step, new tensor in no_grad'] = program('step_new_no', open(H + '/code/step_right.py').read().replace('        table -= 4 * table.grad ', '        table = table - 4 * table.grad '))
D['programs']['cleared too early'] = program('step_early', open(H + '/code/step_right.py').read().replace('    loss.backward()                   # adds to table.grad\n', '    loss.backward()\n    table.grad = None\n'))

def learn(t): t.requires_grad = True; return t
def say(f):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        try: r = f(); r = r.tolist() if torch.is_tensor(r) else r
        except Exception as e: r = type(e).__name__ + ': ' + ptw.scrub(str(e).split('\n')[0])
    return {'result': r, **({'warning': ptw.scrub(str(w[0].message)).split(' (Triggered')[0]} if w else {})}
T = learn(new_table()); L = loss_of(T); L.backward(); D['slopes'] = T.grad.tolist(); D['loss'] = L.item()
D['say'] = {'backward twice on one loss': say(L.backward), 'backward on scores': say(lambda: T[x].backward()), 'numpy': say(lambda: T[x].numpy()), 'whole numbers': say(lambda: learn(torch.tensor([1, 2]))),
            'item and back': say(lambda: torch.tensor(loss_of(T).item()).backward()), 'loss under no_grad': say(lambda: torch.no_grad()(loss_of)(T).backward())}
z = learn(new_table()); d = z.detach(); d[0, 0] = 9; D['say']['write into detach'] = z[0, 0].item()

# section 1: the curve of the loss over one score, and other sizes of the move
def at(v, dt=torch.float64): t = new_table().to(dt); t[0, 1] = v; return loss_of(t).item()
s = new_table()[0, 1].item(); D['curve'] = [[round(v, 3), round(at(v), 5)] for v in np.linspace(-1.5, 4.5, 61)]; D['score'] = s
D['moves'] = []
for h in (1, .1, .01, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7):
    row = [h]
    for dt in (torch.float32, torch.float64):
        a = new_table().to(dt); b = a.clone(); b[0, 1] += h; row.append((loss_of(b).item() - loss_of(a).item()) / h)
    D['moves'].append(row)
# largest difference of a small move (0.001, float32) and .grad over all nine scores
D['worst of nine, 0.001, float32'] = max(abs((loss_of(new_table() + torch.eye(9)[k].reshape(3, 3) * .001).item() - D['loss']) / .001 - D['slopes'][k // 3][k % 3]) for k in range(9))

# section 4: the two scripts, every step; what .grad holds; other step sizes and other batches
st, s2 = ptw.stage('stage1_tensors'), ptw.stage('stage2_autograd')
def run(size, clear, seed=0, steps=300, from_step=None):
    rng, t, o, g = np.random.default_rng(seed), torch.zeros(43, 43, requires_grad=True), [], []
    for i in range(steps):
        l = s2.loss_of(t, *st.batch(rng)); old = 0 if t.grad is None else t.grad.clone(); l.backward(); o.append(l.item()); g.append([(t.grad - old).abs().sum().item(), t.grad.abs().sum().item()])
        with torch.no_grad(): t -= size * t.grad
        if clear or (from_step is not None and i >= from_step): t.grad = None
    return o, g
A, _ = run(10, True); B, g = run(10, False); D['runs'] = {'cleared': [round(v, 4) for v in A], 'kept': [round(v, 4) for v in B]}
D['kept'] = {'sum of sizes, [new, stored]': {i: [round(v, 3) for v in g[i]] for i in (0, 1, 2, 10, 100, 299)}, 'first step above ln 43 after step 0': next(i for i in range(1, 300) if B[i] > np.log(43)), 'steps above ln 43': int(sum(v > np.log(43) for v in B)), 'steps below the cleared run': int(sum(b < a - 1e-4 for a, b in zip(A, B))), 'last step below the cleared run': max(i for i, (a, b) in enumerate(zip(A, B)) if b < a - 1e-4), 'mean of the last 50, [cleared, kept]': [round(sum(q[-50:]) / 50, 4) for q in (A, B)]}
D['kept']['cleared from step 200 on, loss at step 299'] = run(10, False, from_step=200)[0][299]
# does the new slope point the way of the stored sum? the part of the new slopes, by size, with the opposite sign, for three series of batches
def opposite(seed):
    rng, t, o = np.random.default_rng(seed), torch.zeros(43, 43, requires_grad=True), []
    for i in range(300):
        old = torch.zeros(43, 43) if t.grad is None else t.grad.clone(); s2.loss_of(t, *st.batch(rng)).backward(); new = t.grad - old; o.append(((new.abs() * (old * new < 0)).sum() / new.abs().sum()).item())
        with torch.no_grad(): t -= 10 * t.grad
    return [round(float(np.mean(o[a:b])), 3) for a, b in ((1, 4), (100, 300))]
D['new slopes against the stored sum, by size, steps 1 to 3 and 100 to 299'] = [opposite(q) for q in range(3)]
# means over the last 50 steps, three series of batches: [step size, steps, cleared x 3, never cleared x 3]
def tail(size, c, seed, steps): return round(sum(run(size, c, seed, steps)[0][-50:]) / 50, 4)
D['sizes'] = [[size, steps] + [[tail(size, c, seed, steps) for seed in range(3)] for c in (True, False)] for size, steps in ((.1, 300), (1, 300), (10, 300), (30, 300), (.1, 4000), (1, 4000))]
# the optimizer: a tensor without slopes is skipped; step() needs no no_grad and equals the update by hand; zero_grad() leaves None
def optimizer():
    t, u, q = learn(new_table()), learn(new_table()), learn(torch.ones(2)); opt = torch.optim.SGD([t, q], lr=4); loss_of(t).backward(); loss_of(u).backward(); before = q.tolist(); w = say(opt.step)
    with torch.no_grad(): u -= 4 * u.grad
    o = {'step() says': w, 'skipped tensor unchanged': q.tolist() == before and q.grad is None, 'same as by hand': torch.equal(t, u)}; opt.zero_grad(); o['grad after zero_grad()'] = t.grad; return o
D['optimizer'] = optimizer()
t = learn(new_table()); l = t.sum(); l.backward(); l.backward(); D['sum, backward twice'] = t.grad[0].tolist()
# the hand example, two rounds without clearing
t = learn(new_table()); D['two rounds'] = []
for i in range(2):
    l = loss_of(t); old = torch.zeros(3, 3) if t.grad is None else t.grad.clone(); l.backward(); r = {'loss': l.item(), 'row': t[0].tolist(), 'new': (t.grad - old)[0].tolist(), 'stored': t.grad[0].tolist()}
    with torch.no_grad(): t -= 4 * t.grad
    D['two rounds'].append({**r, 'row after': t[0].tolist()})
D['halves'] = []
for i in range(2): t = learn(new_table()); l = loss_of(t, x[i], y[i]); l.backward(); D['halves'].append({'loss': l.item(), 'slopes': t.grad.tolist()})

# section 6: where the slope is lost
def cut(fn):
    t, second = learn(new_table()), learn(torch.eye(3)); l = F.cross_entropy((fn(t[x]) @ second).reshape(8, 3), y.reshape(8)); l.backward()
    return {'loss': l.item(), 'table': None if t.grad is None else t.grad.tolist(), 'second': second.grad.tolist()}
D['cut'] = {'nothing': cut(lambda r: r), 'detach': cut(lambda r: r.detach()), 'tolist': cut(lambda r: torch.tensor(r.tolist())), 'round': cut(lambda r: r.round())}

# section 6: argmax at a tie; section 2: a whole row raised
def right(t): return (t[x].argmax(-1) == y).float().mean().item()
u = new_table(); u[1, 2] += .001; v = new_table(); v[0, 1] += .001; D['right guesses'] = {'table': right(new_table()), "'h' after 'e' raised": right(v), "'s' after 'h' raised": right(u), "row 'h'": new_table()[1].tolist()}
u = new_table().double(); u[0] += .5; D['whole row raised by 0.5, change of the loss'] = loss_of(u).item() - loss_of(new_table().double()).item()
a = new_table(); a[0, 1] += 1e-6; D['loss after a move of 0.000001, float32'] = [loss_of(new_table()).item(), loss_of(a).item(), float(np.spacing(np.float32(1.3002363)))]

# section 7: gradcheck
def own_loss(t): p = t[x].reshape(8, 3).exp(); p = p / p.sum(dim=1, keepdim=True).detach(); return -p[torch.arange(8), y.reshape(8)].log().mean()
calls = [0]
def counted(t): calls[0] += 1; return loss_of(t)
G = torch.autograd.gradcheck; d = lambda: learn(new_table().double())
D['gradcheck'] = {'right': G(counted, d()), 'runs of the function': calls[0], 'own': say(lambda: G(own_loss, d())), 'right, float32': say(lambda: G(loss_of, learn(new_table())))}
base, seen = new_table().double(), []
def watched(t): seen.append(int((t != base).sum())); return loss_of(t)
G(watched, d()); D['gradcheck']['runs with the table unmoved, and with one score moved'] = [seen.count(0), seen.count(1)]
seen.clear(); G(watched, d(), fast_mode=True); D['gradcheck']['runs in fast mode'] = len(seen)
t = learn(new_table()); own_loss(t).backward(); D['own slopes'] = t.grad.tolist(); D['50 steps of 4, last loss'] = {}
for name, fn in (('right', loss_of), ('own', own_loss)):
    t = learn(new_table())
    for _ in range(50):
        l = fn(t); l.backward()
        with torch.no_grad(): t -= 4 * t.grad
        t.grad = None
    D['50 steps of 4, last loss'][name] = l.item(); D.setdefault('after 50 updates', {})[name] = fn(t).item()

# the limit of gradcheck applied to a move of 0.001: the nine differences and what is allowed
D['limit, move 0.001'] = {}
for name, dt in (('float32', torch.float32), ('float64', torch.float64)):
    base = torch.tensor([[1, 6, 3], [2, 1, 2], [3, 4, 1]], dtype=dt).log(); t = learn(base.clone()); loss_of(t).backward(); q = []
    for k in range(9): b = base.clone(); b[k // 3, k % 3] += .001; g = t.grad[k // 3, k % 3].item(); q.append([abs((loss_of(b).item() - loss_of(base).item()) / .001 - g), 1e-5 + 1e-3 * abs(g)])
    D['limit, move 0.001'][name] = q

# section 8: what the record keeps
def kept(fn):
    s = []
    with torch.autograd.graph.saved_tensors_hooks(lambda v: (s.append(v), v)[1], lambda v: v): fn()
    return s
blocks = lambda s: {(v.untyped_storage().data_ptr()): v.untyped_storage().nbytes() for v in s}
big, rng = torch.zeros(43, 43, requires_grad=True), np.random.default_rng(0)
def predict(n):
    total = 0
    for _ in range(n): total = total + s2.loss_of(big, *st.batch(rng))
    return total / n
D['record'] = {}
for n in (1, 100):
    for name, mode in (('recorded', torch.enable_grad), ('no_grad', torch.no_grad), ('inference_mode', torch.inference_mode)):
        with mode(): s = kept(lambda: predict(n))
        b = blocks(s); D['record'][f'{n}, {name}'] = {'blocks': len(b), 'bytes': sum(b.values()), 'sizes': sorted(b.values(), reverse=True)[:4]}
f = s2.loss_of(big, *st.batch(np.random.default_rng(0))).grad_fn; D['the last number kept'] = f._saved_total_weight.item()
from model import GPTConfig, get_batch, make_model
cfg = GPTConfig(); m = make_model(cfg, 'cpu'); xb, yb = get_batch(cfg, 0, 'cpu'); own = {p.untyped_storage().data_ptr() for p in m.parameters()}
b = {k: v for k, v in blocks(kept(lambda: m(xb, yb))).items() if k not in own}
fwd = sum(ptw.count_ops(lambda: m(xb, yb))[1].values())
def both(): r = m(xb, yb); (r[1] if isinstance(r, tuple) else r).backward()
D['small GPT'] = {'parameters': ptw.count_params(m), 'bytes of the parameters': ptw.count_bytes(m.parameters()), 'operations forward': fwd, 'operations backward': sum(ptw.count_ops(both)[1].values()) - fwd, 'blocks kept beside the parameters': len(b), 'bytes kept beside the parameters': sum(b.values())}
MEMORY = """import os, sys
sys.path.insert(0, %r)
import torch
torch.set_num_threads(4)
from model import GPTConfig, get_batch, make_model
cfg = GPTConfig(); m = make_model(cfg, 'cpu'); rss = lambda: int(open('/proc/self/statm').read().split()[1]) * os.sysconf('SC_PAGE_SIZE')
def add(n):
    total = 0
    for i in range(n): r = m(*get_batch(cfg, i, 'cpu')); total = total + (r[1] if isinstance(r, tuple) else r)
    return total
with torch.no_grad(): add(5)
own = {p.untyped_storage().data_ptr() for p in m.parameters()}; kept = {}
def note(v):
    q = v.untyped_storage()
    if q.data_ptr() not in own: kept[q.data_ptr()] = q.nbytes()
    return v
a = rss(); keep = add(100); print(rss() - a); del keep
with torch.autograd.graph.saved_tensors_hooks(note, lambda v: v): keep = add(100)
print(sum(kept.values()))
""" % os.path.dirname(os.path.abspath(sys.modules['model'].__file__))
tmp_out = program('memory_run', MEMORY)['out'].split(); D['small GPT, 100 losses added up'] = {'growth of the process': int(tmp_out[0]), 'bytes kept beside the parameters': int(tmp_out[1])}
c = ptw.count_ops(lambda: loss_of(learn(new_table())))[1]; D['operations, hand example, forward'] = dict(c)

# Advanced
def adv():
    o = {}
    t = learn(new_table()); r = t[x]; r.retain_grad(); loss_of_scores = F.cross_entropy(r.reshape(8, 3), y.reshape(8)); loss_of_scores.backward(); o['retain_grad, window 0, place 1'] = r.grad[0, 1].tolist()
    t = learn(new_table()); g, = torch.autograd.grad(loss_of(t), t); o['autograd.grad'] = [g[0].tolist(), t.grad]
    t = learn(new_table()); per = F.cross_entropy(t[x].reshape(8, 3), y.reshape(8), reduction='none'); per.backward(torch.full((8,), 1 / 8)); o['eight losses with weights 1/8'] = t.grad[0].tolist()
    o['two-sided, 0.001, float64'] = (lambda a, h: [(at(a + h) - at(a)) / h, (at(a + h) - at(a - h)) / (2 * h)])(new_table().double()[0, 1].item(), .001)
    e64 = lambda h: loss_of(torch.tensor([[1, 6, 3], [2, 1, 2], [3, 4, 1]], dtype=torch.float64).log() + torch.tensor([[0, h, 0], [0, 0, 0], [0, 0, 0]], dtype=torch.float64)).item(); o['logarithm in float64: one side, both sides'] = [(e64(.001) - e64(0)) / .001, (e64(.001) - e64(-.001)) / .002]
    t = learn(new_table()); ids = []
    for clear in ('none', 'zero'):
        t.grad = torch.ones(3, 3)
        if clear == 'none': t.grad = None
        else: t.grad.zero_()
        ids.append(None if t.grad is None else t.grad.tolist())
    o['clear'] = ids
    p = {}
    for how in ('None', 'zeros'):
        w = torch.ones(1, requires_grad=True); opt = torch.optim.AdamW([w], lr=.1); (3 * w).sum().backward(); opt.step(); v = w.item(); w.grad = None if how == 'None' else torch.zeros(1); opt.step(); p[how] = [v, w.item()]
    o['AdamW, a step after clearing with'] = p
    with torch.no_grad():
        a = new_table() * 2; b = torch.ones(3, requires_grad=True); o['made under no_grad'] = [a.requires_grad, b.requires_grad]
        with torch.enable_grad(): o['enable_grad inside'] = (T * 2).requires_grad
    m = learn(new_table()); o['a marked tensor moved to another device or type is a leaf'] = [m.to('meta').is_leaf, m.double().is_leaf]
    frozen, sec = new_table(), learn(torch.eye(3)); F.cross_entropy((frozen[x] @ sec).reshape(8, 3), y.reshape(8)).backward(); o['frozen'] = [frozen.grad, sec.grad is not None]
    return o
D['advanced'] = adv()
shutil.rmtree(tmp); json.dump(D, open(H + '/l3.json', 'w'), indent=1); print(json.dumps({k: v for k, v in D.items() if k not in ('curve', 'runs')}, indent=1))
