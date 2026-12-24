"""Everything that lesson 10 prints or counts, run on torch 2.16.0 on the CPU. Writes l10.json.   python -B measure.py   (about a minute)
Every program in code/ runs as a file of its own, in a temporary folder with hand.py beside it; its output, and the last line of its error, are what the page
shows. The variants (one line replaced) and the counts below are this script's own."""
import json, os, re, shutil, subprocess, sys, tempfile, warnings
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.normpath(H + '/../../../src/world')
os.environ.update(CUDA_VISIBLE_DEVICES='', OMP_NUM_THREADS='4'); sys.path[:0] = [H + '/code', W]
import torch, torch.nn.functional as F
from hand import x, y, new_table, loss_of
torch.set_num_threads(4); assert torch.__version__.startswith('2.16.0'), torch.__version__
learn = lambda t: t.requires_grad_()
D = {'torch': torch.__version__, 'python': sys.version.split()[0]}

tmp = tempfile.mkdtemp()
for f in os.listdir(H + '/code'):
    if f.endswith('.py'): shutil.copy(f'{H}/code/{f}', tmp)
def program(name, text=None):
    if text: open(f'{tmp}/{name}.py', 'w').write(text)
    r = subprocess.run([sys.executable, '-B', f'{name}.py'], capture_output=True, text=True, cwd=tmp)
    out = {'out': r.stdout.rstrip('\n')}; assert '/home/' not in r.stdout
    if r.returncode:
        out['error'] = [l for l in r.stderr.split('\n') if re.match(r'\w*Error: ', l)][-1]
        m = re.search(r'Error detected in (\w+)\. Traceback of forward call.*?\n  File "[^"]*", line \d+, in \S+\n +(.*?)\n', r.stderr, re.S)
        if m: out['forward line'] = [m.group(1), m.group(2)]
    return out
def variant(label, name, *swaps):
    t = open(f'{H}/code/{name}.py').read()
    for a, b in swaps: assert t.count(a) == 1, (label, a); t = t.replace(a, b)
    D['programs'][label] = program('v', t)
t = learn(new_table()); part = t.exp(); at = part.data_ptr(); part /= part.sum(-1, keepdim=True); m = part.grad_fn; D['division in place'] = {'keeps the old 6': round(m._saved_self[0, 1].item(), 4), 'in its own memory': m._saved_self.data_ptr() != at}
D['programs'] = {f[:-3]: program(f[:-3]) for f in sorted(os.listdir(H + '/code')) if f.endswith('.py') and f != 'hand.py'}
W1 = 'part /= total                  # in place: now probabilities'
variant('puzzle, repaired', 'puzzle', (W1, 'part = part / total'))
variant('puzzle, data', 'puzzle', (W1, 'part.data /= total'))
variant('puzzle, detach', 'puzzle', (W1, 'part.detach().div_(total)'))
variant('puzzle, no_grad', 'puzzle', (W1, 'with torch.no_grad(): part /= total'))
variant('puzzle, view', 'puzzle', (W1, 'part.t().div_(total.t())'))
variant('puzzle, anomaly', 'puzzle', ('import torch\n', 'import torch\ntorch.autograd.set_detect_anomaly(True, check_nan=False)\n'))
variant('puzzle, clone first', 'puzzle', (W1, 'part = part.clone(); part /= total'))
D['part + 1e-9 changes no digit'] = torch.equal(new_table().exp() + 1e-9, new_table().exp())
variant('puzzle, a large number', 'puzzle', ('total += 1e-9                  # in place: never divide by 0', 'total += 100'), (W1, 'part = part / total'))
variant('puzzle, a tiny number into part', 'puzzle', (W1, 'part += 1e-9'))
variant('two, no retain', 'two', ('retain_graph=True', ''))
variant('two, added', 'two', ('loss_0.backward(retain_graph=True)      # keep the numbers: once more\nprint(table.grad[0])\nloss_1.backward()', '(loss_0 + loss_1).backward()'))
variant('memory, retain', 'memory', ('loss.backward()', 'loss.backward(retain_graph=True)'))
variant('memory, detach', 'memory', ('    fade.grad = None\n', '    fade.grad = None\n    state = state.detach()\n'))
K = 'loss_a.backward(retain_graph=True)      # keep the numbers: once more\noptimizer.step()                        # writes into the weights\nloss_b.backward()\n'; SHOW = 'print(model[1].weight.grad.flatten().tolist())\n'
variant('losses, no retain', 'losses', ('retain_graph=True', ''))
variant('losses, step last, no retain', 'losses', (K, 'loss_a.backward()\nloss_b.backward()\noptimizer.step()\n'))
variant('losses, step last', 'losses', (K, 'loss_a.backward(retain_graph=True)\nloss_b.backward()\n' + SHOW + 'optimizer.step()\n'))
variant('losses, sum', 'losses', (K, '(loss_a + loss_b).backward()\n' + SHOW + 'optimizer.step()\n'))
for name in ('SGD', 'Adam', 'AdamW'):
    variant('losses, fused ' + name, 'losses', ('SGD(model.parameters(), lr=0.1)', name + '(model.parameters(), lr=0.1, fused=True)'), (K, 'before, noted = model[3].weight.detach().clone(), model[3].weight._version\n' + K + SHOW + 'print(noted, model[3].weight._version, (model[3].weight - before).abs().max().item())\n'))
G = {k: json.loads(D['programs'][k].pop('out').split('\n')[0]) for k in ('losses, sum', 'losses, step last')}; far = lambda u, v: max(abs(a - b) for a, b in zip(u, v))
D['fused'] = {'largest right slope, first linear layer': max(map(abs, G['losses, sum'])), 'step last, off by': far(*G.values())}
for name in ('SGD', 'Adam', 'AdamW'):
    p = D['programs']['losses, fused ' + name]; a, b = p.pop('out').split('\n'); D['fused'][name] = {'error': p.get('error'), 'off by': far(json.loads(a), G['losses, sum']), 'counter before, after, weights moved by': [float(v) for v in b.split()]}
variant('spread, anomaly', 'spread', ('import torch\n', 'import torch\ntorch.autograd.set_detect_anomaly(True)\n'))
variant('spread, repaired', 'spread', ('logs = p.log()                              # ln 0 is -inf\nsafe = torch.where(p > 0, logs, 0.)         # 0 in its place', 'logs = torch.where(p > 0, p, 1.).log()\nsafe = logs'))
variant('together, repaired', 'together', ('row /= row.sum()                # now 0.1, 0.6, 0.3', 'row = row / row.sum()'), ('loss.backward()\n', 'loss.backward()\nprint(table.grad[0])\n'))

def say(f):
    try: r = f(); return None if r is None else str(r)
    except Exception as e: return type(e).__name__ + ': ' + str(e)
def nodes_of(loss):
    seen = []
    def walk(n):
        if n is None or n in seen: return
        seen.append(n); [walk(m) for m, _ in n.next_functions]
    walk(loss.grad_fn); return seen
def ran(loss, **k):                                   # how many nodes one way back runs, counted, and its error
    c = [0]; N = nodes_of(loss); hs = [n.register_prehook(lambda g: c.__setitem__(0, c[0] + 1)) for n in N]
    e = say(lambda: loss.backward(**k)); [h.remove() for h in hs]; return len(N), c[0], e
def kept(f):
    s = []
    with torch.autograd.graph.saved_tensors_hooks(lambda t: (s.append((t.nbytes, t.untyped_storage().data_ptr())), t)[1], lambda t: t): r = f()
    return s, r

# section 2: what the one-place example keeps
score = learn(torch.tensor(6.).log())
def one(): part = score.exp(); return -(part / (part + 4)).log()
s, loss = kept(one); D['one place kept'] = {'tensors': len(s), 'bytes': sum(b for b, _ in s), 'different': len({p for _, p in s})}
D['one place saved'] = {n.name(): {a[7:]: getattr(n, a).item() for a in dir(n) if a.startswith('_saved_') and torch.is_tensor(getattr(n, a))} for n in nodes_of(loss)}
D['one place order'] = [n.name() for n in sorted(nodes_of(loss)[:-1], key=lambda n: -n._sequence_nr()) if 'Accumulate' not in n.name()]
# section 3: twenty doublings
t = first = learn(torch.tensor(1.))
for _ in range(20): t = t + t
D['doubling'] = [*ran(t)[:2], first.grad.item()]
t = learn(torch.tensor(2.)); loss, order = t.exp() + t.log(), []
for m in nodes_of(loss): m.register_prehook(lambda g, m=m: order.append(m.name()))
loss.backward(); D['two ready'] = order
# section 4: which write is noticed. One operation on i, then 1 is added in place to its result or to its input
OPS = {'i + b': lambda i, b: i + b, 'i * b': lambda i, b: i * b, 'i.log()': lambda i, b: i.log(), 'i.exp()': lambda i, b: i.exp(), 'i.sigmoid()': lambda i, b: i.sigmoid(), 'i.relu()': lambda i, b: i.relu()}
def write(op, where):
    i = learn(torch.tensor([1., 6., 3.])) + 0; r = op(i, learn(torch.tensor([2., 5., 4.])))
    if where == 'result': r += 1
    else: i += 1
    e = say(lambda: (r * r).sum().backward()); assert e is None or 'modified by an inplace operation' in e
    if e is None:                                     # where it works, the slopes are those of the same program without a write in place
        def slope(w): u = learn(torch.tensor([1., 6., 3.])); i = u + 0; r = op(i, torch.tensor([2., 5., 4.])); r, i = w(r, i); (r * r).sum().backward(); return u.grad
        def inplace(r, i):
            if where == 'result': r += 1
            else: i += 1
            return r, i
        assert torch.equal(slope(inplace), slope(lambda r, i: (r + 1, i) if where == 'result' else (r, i + 1))), (op, where)
    return e is None
D['writes'] = {n: {'kept': [b for b, _ in kept(lambda: f(learn(torch.tensor([1., 6., 3.])), learn(torch.tensor([2., 5., 4.]))))[0]], 'result': write(f, 'result'), 'input': write(f, 'input')} for n, f in OPS.items()}
# the .data trap: slopes of all rows, the function that has these slopes, training with it; a write that nobody keeps
def forward(t, how):
    part = t.exp(); total = part.sum(-1, keepdim=True)
    if how == 'right': part = part / total
    elif how == 'data': part.data /= total
    return -part[x, y].log().mean()                   # 'none': no division at all
def slopes(f): t = learn(new_table()); l = f(t); l.backward(); return {'loss': l.item(), 'slopes': t.grad.tolist()}
D['data'] = {k: slopes(lambda t: forward(t, k)) for k in ('right', 'data', 'none')}; D['data']['minus the mean score'] = slopes(lambda t: -t[x, y].mean())
def train(f, steps=50):
    t = learn(new_table())
    for _ in range(steps):
        l = f(t); l.backward()
        with torch.no_grad(): t -= 4 * t.grad
        t.grad = None
    return l.item()
D['50th loss'] = {k: train(lambda t: forward(t, k)) for k in ('right', 'data')}
def doubled(t, how):
    s = t.clone()
    if how == 'recorded': s *= 2
    else: s.detach().mul_(2)
    return F.cross_entropy(s[x].reshape(-1, 3), y.reshape(-1))
D['doubled'] = {k: slopes(lambda t: doubled(t, k)) for k in ('recorded', 'detach')}
def message(f): return say(f).split('. Hint')[0]
def by(op, recorded, leaf=False):                     # which operation the message names
    u = learn(torch.tensor([1., 2.])); i = u if leaf else u.sin(); r = op(i)
    with torch.set_grad_enabled(recorded): i *= 2
    r.sum().backward()
D['named'] = {'log keeps sin, recorded *= 2': message(lambda: by(torch.log, True)), 'log keeps sin, *= 2 under no_grad': message(lambda: by(torch.log, False)), 'log keeps a leaf': message(lambda: by(torch.log, False, True))}
def conv(write):                                      # only img marked: a convolution keeps img all the same
    img, k = learn(torch.ones(1, 1, 4, 4)) + 0, torch.ones(1, 1, 2, 2); r = F.conv2d(img, k); n = [s for s, _ in kept(lambda: F.conv2d(img, k))[0]]
    if write: img += 1
    r.sum().backward(); return n
D['conv, only img marked'] = {'kept': conv(False), 'then img += 1': message(lambda: conv(True))}
def leaf(): t = learn(new_table()); t += 1
D['write into a marked leaf'] = say(leaf)
# section 5: nodes run by each way back of the model with a memory
text = torch.tensor([2, 0, 0, 1, 0, 2, 0, 0, 2]); D['memory'] = {}
for mode, update in (('plain', True), ('retain', True), ('retain', False), ('detach', True)):
    table, fade, state, R = learn(new_table()), learn(torch.tensor(.5)), torch.zeros(3), []
    for i in range(8):
        state = fade * state + table[text[i]]; loss = F.cross_entropy(state, text[i + 1]); R.append((round(loss.item(), 4), *ran(loss, retain_graph=mode == 'retain')))
        if R[-1][-1]: break
        if update:
            with torch.no_grad(): table -= table.grad; fade -= .1 * fade.grad
            table.grad = fade.grad = None
        if mode == 'detach': state = state.detach()
    if mode == 'retain' and not update: D['memory nodes'] = sorted(n.name() for n in nodes_of(loss))
    D['memory'][mode + ('' if update else ', no update')] = R
def product(update_fade, update_table):               # what step i's product fade * state keeps, and the end
    table, fade, state, R = learn(new_table()), learn(torch.tensor(.5)), torch.zeros(3), []
    for i in range(8):
        prod = fade * state; R.append({'fade is at': fade._version, 'keeps fade': prod.grad_fn._saved_self is not None, 'keeps state': prod.grad_fn._saved_other is not None}); state = prod + table[text[i]]
        e = say(lambda: F.cross_entropy(state, text[i + 1]).backward(retain_graph=True))
        if e: return R, f'step {i}: ' + e.split('. Hint')[0]
        with torch.no_grad():
            if update_table: table -= table.grad
            if update_fade: fade -= .1 * fade.grad
        table.grad = fade.grad = None
    return R, 'runs'
R, end = product(True, True); D['product'] = {'steps 0 to 2': R, 'both updated': end, 'only table': product(False, True)[1], 'only fade': product(True, False)[1]}
def collected(one):                                   # slopes collected over 8 steps: a backward for each, or one for the sum
    table, fade, state, total = learn(new_table()), learn(torch.tensor(.5)), torch.zeros(3), 0
    for i in range(8):
        state = fade * state + table[text[i]]; l = F.cross_entropy(state, text[i + 1]); total = total + l
        if not one: l.backward(retain_graph=True)
    if one: total.backward()
    return torch.cat([table.grad.flatten(), fade.grad.view(1)])
D['collected, largest difference'] = (collected(True) - collected(False)).abs().max().item()
D['sum of doubled twice'] = say(lambda: (lambda l: (l.backward(), l.backward()))((learn(new_table()) * 2).sum()))
D['sum twice'] = say(lambda: (lambda l: (l.backward(), l.backward()))(learn(new_table()).sum()))
# section 6
from own import OwnExp
class RoundPass(torch.autograd.Function):
    @staticmethod
    def forward(ctx, t): return t.round()
    @staticmethod
    def backward(ctx, slope): return slope
one_score = lambda: learn(torch.tensor([6.], dtype=torch.float64).log())
D['gradcheck'] = {'RoundPass': say(lambda: torch.autograd.gradcheck(RoundPass.apply, (one_score(),))), 'round': say(lambda: torch.autograd.gradcheck(torch.round, (one_score(),)))}
class Hidden(torch.autograd.Function):                # the result stored past save_for_backward
    @staticmethod
    def forward(ctx, t): ctx.result = t.exp(); return ctx.result
    @staticmethod
    def backward(ctx, slope): return slope * ctx.result
def own_puzzle(f): t = learn(new_table()); part = f(t); part /= part.sum(-1, keepdim=True); (-part[x, y].log().mean()).backward(); return t.grad[0].tolist()
D['ctx.result'] = {'stored on ctx': own_puzzle(Hidden.apply), 'save_for_backward': say(lambda: own_puzzle(OwnExp.apply)).split('. Hint')[0]}
D['rounding, 30 losses'] = (lambda t: [(lambda l: (l.backward(), t.data.sub_(4 * t.grad), setattr(t, 'grad', None), l.item())[-1])(loss_of(RoundPass.apply(t))) for _ in range(30)])(learn(new_table()))
D['gradcheck of exp in float32'] = say(lambda: torch.autograd.gradcheck(torch.exp, (learn(torch.tensor([1., 2.])),))).split(',')[0]
D['igamma'] = say(lambda: torch.igamma(learn(torch.tensor(1.)), torch.tensor(2.)).backward())
t = learn(new_table()); D['softmax leaves'] = [t.softmax(-1).grad_fn.name(), t.softmax(-1).grad_fn.next_functions[0][0].name()]
p = OwnExp.apply(learn(new_table())); p /= 2; D['own, written to'] = say(lambda: p.sum().backward())
# a real case: two losses, one update between them; and ReLU(inplace=True)
def net(act):
    torch.manual_seed(0); return torch.nn.Sequential(torch.nn.Embedding(43, 32), torch.nn.Linear(32, 32), act, torch.nn.Linear(32, 43))
m = net(torch.nn.ReLU()); D['counter of a new weight'] = [m[3].weight._version, list(m[3].weight.shape)]; z = torch.ones(3); z += 0; D['counter after += 0'] = z._version
c = torch.arange(8); D['relu in place'] = {'after Linear': say(lambda: net(torch.nn.ReLU(inplace=True))(c).mean().backward()), 'after exp': say(lambda: torch.nn.ReLU(inplace=True)(learn(new_table()).exp()).sum().backward())}
# the hook that sees the 6 of the one-place example, and retain_grad
score = learn(torch.tensor(6.).log()); part = score.exp(); part.retain_grad(); seen = []; part.register_hook(lambda g: seen.append(g.item())); (-(part / (part + 4)).log()).backward(); D['hook on part'] = [seen, part.grad.item()]
# the combined problem
table = learn(new_table()); part = table.exp(); row = part[0]; row /= row.sum(); D['together'] = {'part': part.tolist(), 'counters': [part._version, row._version], 'same storage': part.untyped_storage().data_ptr() == row.untyped_storage().data_ptr()}
s = json.dumps(D, indent=1); assert '/home/' not in s; open(H + '/l10.json', 'w').write(s + '\n'); print('ok', len(s))
