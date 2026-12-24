"""Everything that lesson 4 prints or counts, run on torch 2.16.0, CPU only. Writes l4.json (about a minute).
usage: OMP_NUM_THREADS=4 PYTHONPATH=<course>/src/world:<course>/src/world/stages:<course>/src/model <venv>/bin/python -B measure.py   (<course> = the topic's folder)
Every program in code/ is run as it stands on the page; its output, or the last lines of its error, is what the page shows.
puzzle.py uses batches.py and the page of the book from lesson 0 (../../../src/lesson0, ../../../src/model/data.txt)."""
import contextlib, copy, io, json, math, os, shutil, sys, tempfile, traceback
os.environ['CUDA_VISIBLE_DEVICES'] = ''
H = os.path.dirname(os.path.abspath(__file__)); COURSE = os.path.normpath(H + '/../../../src')
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
torch.set_num_threads(4); assert torch.__version__.startswith('2.16.0'), torch.__version__
work = tempfile.mkdtemp(dir=os.environ.get('KB_TMP')); shutil.copy(COURSE + '/model/data.txt', work + '/alice.txt'); os.chdir(work); sys.path.insert(0, COURSE + '/lesson0')
import batches
D = {'torch': torch.__version__, 'python': sys.version.split()[0], 'programs': {}}


def program(name, *change):
    """(output and error, variables) of a program of the page, with lines changed for a variant."""
    src = open(f'{H}/code/{name}.py').read()
    for a, b in change:
        assert src.count(a) == 1, (name, a); src = src.replace(a, b)
    batches.rng = np.random.default_rng(0); say, ns, r = io.StringIO(), {'__name__': 'page'}, {}
    try:
        with contextlib.redirect_stdout(say): exec(compile(src, name + '.py', 'exec'), ns)
    except Exception as e:
        r['error'] = type(e).__name__ + ': ' + str(e).strip()
        r['line'] = src.split('\n')[[f.lineno for f in traceback.extract_tb(e.__traceback__) if f.filename == name + '.py'][0] - 1].strip()
    r['out'] = say.getvalue().rstrip('\n'); return r, ns


def error(f):
    try: return {'value': str(f())}
    except Exception as e: return {'error': type(e).__name__ + ': ' + str(e).strip()}


P = D['programs']
for n in ('a_list', 'module', 'linear', 'embedding', 'found', 'mini', 'to', 'look', 'dropout', 'four', 'load', 'tied'): P[n] = program(n)[0]
# section 1: one table left off the list
P['a_list, second forgotten'], ns = program('a_list', ('learned = [table, second]  ', 'learned = [table]  '))
D['forgotten table has requires_grad'] = ns['second'].requires_grad; D['forgotten table unchanged'] = torch.equal(ns['second'].detach(), torch.tensor([[1., 0., 2.], [0., 1., 1.], [1., -1., 1.]]))
P['no super'] = program('module', ('        super().__init__()                  # an empty list\n', ''))[0]
P['look, buffer'], ns = program('look', ('self.back = lower / lower.sum(dim=1, keepdim=True)', 'self.back = nn.Buffer(lower / lower.sum(dim=1, keepdim=True))'))
m = ns['model']; D['look'] = {'parameters': [n for n, _ in m.named_parameters()], 'buffers': [n for n, _ in m.named_buffers()], 'state_dict': list(m.state_dict()), 'dtype': str(m.back.dtype), 'requires_grad': m.back.requires_grad}
P['look, register_buffer'], ns = program('look', ('self.back = lower / lower.sum(dim=1, keepdim=True)', 'self.register_buffer("back", lower / lower.sum(dim=1, keepdim=True))'))
D['look']['register_buffer the same'] = list(ns['model'].state_dict()) == D['look']['state_dict']
P['look, persistent=False'], ns = program('look', ('self.back = lower / lower.sum(dim=1, keepdim=True)', 'self.back = nn.Buffer(lower / lower.sum(dim=1, keepdim=True), persistent=False)'))
D['look']['persistent=False'] = {'state_dict': list(ns['model'].state_dict()), 'moved': str(ns['model'].back.dtype)}
D['look']['one column'] = (m.back.float() @ torch.tensor([2., 6., 1., 11.])).tolist()

# ---- the puzzle: as printed, and with ModuleList; which numbers moved, bit for bit; five seeds; the world's f03
LIST = ('self.layers = [nn.Linear(32, 32), nn.Linear(32, 32)]', 'self.layers = nn.ModuleList([nn.Linear(32, 32), nn.Linear(32, 32)])')
KEEP = ('print("seen:"', 'START = {n: t.detach().clone() for n, t in EVERY(net)}\nprint("seen:"')
def every(net):
    out = [('table.weight', net.table.weight)]
    for i, l in enumerate(net.layers): out += [(f'layers.{i}.weight', l.weight), (f'layers.{i}.bias', l.bias)]
    return out + [('out.weight', net.out.weight), ('out.bias', net.out.bias)]
builtins = __import__('builtins'); builtins.EVERY = every
D['puzzle'] = {}; kept = {}
for kind, ch in (('list', []), ('ModuleList', [LIST])):
    r, ns = program('puzzle', KEEP, *ch); net = ns['net']; kept[kind] = (net, ns)
    t = every(net); eq = {n: torch.equal(p, ns['START'][n]) for n, p in t}
    D['puzzle'][kind] = {'out': r['out'], 'all': sum(p.numel() for _, p in t), 'numbers': {n: p.numel() for n, p in t}, 'seen': sum(p.numel() for p in net.parameters()), 'not one bit changed': sum(p.numel() for n, p in t if eq[n]), 'unchanged': [n for n in eq if eq[n]],
                         'largest slope left in .grad': {n: None if p.grad is None else round(p.grad.abs().max().item(), 4) for n, p in t}, 'state_dict': list(net.state_dict()), 'shapes': [list(v.shape) for v in net.state_dict().values()], 'print': str(net)}
W = json.load(open(COURSE + '/world/failures/outputs.json'))['f03_plain_list']['printed']; D['f03'] = W
for k, l in (('list', W[0]), ('ModuleList', W[1])): assert l.endswith(D['puzzle'][k]['out'].split()[-1]) and str(D['puzzle'][k]['seen']) in l, (l, D['puzzle'][k]['out'])
D['seeds'] = [[s] + [program('puzzle', ('torch.manual_seed(0)', f'torch.manual_seed({s})'), *ch)[0]['out'].split()[-1] for ch in ([], [LIST])] for s in range(5)]
D['empty'] = error(lambda: torch.optim.AdamW(nn.Module().parameters()))
Net = {k: v[1]['Net'] for k, v in kept.items()}
# a layer that is added after the optimiser was made
torch.manual_seed(0); n = Net['ModuleList'](); o = torch.optim.AdamW(n.parameters(), lr=.003); n.layers.append(nn.Linear(32, 32));  D['late'] = {'model': sum(p.numel() for p in n.parameters()), 'optimiser': sum(p.numel() for g in o.param_groups for p in g['params'])}
# the test on one batch: which tensors have moved after one update
torch.manual_seed(0); n = Net['list'](); names = [k for k, _ in every(n)]; before = [t.detach().clone() for _, t in every(n)]; o = torch.optim.AdamW(n.parameters(), lr=.003); batches.rng = np.random.default_rng(0); x, y = [torch.from_numpy(a) for a in batches.batch()]
F.cross_entropy(n(x), y).backward(); D['largest slope of layer 0 in the first step'] = round(n.layers[0].weight.grad.abs().max().item(), 4); o.step(); D['one update'] = {k: not torch.equal(a, t) for k, a, (_, t) in zip(names, before, every(n))}
D['list net in float64'] = error(lambda: Net['list']().to(torch.float64)(x))
n = Net['list'](); n.drops = [nn.Dropout(.5)]; n.eval(); D['dropout in a list after eval()'] = n.drops[0].training
# ---- saving and loading: names decide
val = [torch.from_numpy(np.concatenate(v)) for v in zip(*[batches.batch() for _ in range(20)])]
def loss(net):
    with torch.no_grad(): return round(F.cross_entropy(net(val[0]), val[1]).item(), 4)
D['reload'] = {}
for k in ('list', 'ModuleList'):
    net = kept[k][0]; torch.manual_seed(1); new = Net[k](); said = new.load_state_dict(net.state_dict()); D['reload'][k] = {'trained': loss(net), 'said': str(said), 'loaded into a new model': loss(new)}
sd = kept['ModuleList'][0].state_dict(); new = Net['ModuleList'](); D['load'] = {'into the list model': error(lambda: Net['list']().load_state_dict(sd))}
ren = {('lookup.weight' if k == 'table.weight' else k): v for k, v in sd.items()}; torch.manual_seed(1); new = Net['ModuleList'](); r = new.load_state_dict(ren, strict=False); D['load']['strict=False'] = {'missing': r.missing_keys, 'unexpected': r.unexpected_keys, 'loss': loss(new), 'right': loss(kept['ModuleList'][0])}
P['load, strict=False'] = program('load', ('New().load_state_dict(saved)', 'print(New().load_state_dict(saved, strict=False))'))[0]
P['load, repaired'] = program('load', ('New().load_state_dict(saved)', 'saved["lookup.weight"] = saved.pop("table.weight")\nprint(New().load_state_dict(saved))'))[0]
P['load, other width'] = program('load', ('self.lookup = nn.Embedding(43, 32)  # was: self.table', 'self.table = nn.Embedding(43, 16)'), ('New().load_state_dict(saved)', 'New().load_state_dict(saved, strict=False)'))[0]
layer = nn.Linear(2, 2); snap = layer.state_dict(); deep = copy.deepcopy(snap); 
with torch.no_grad(): layer.weight += 1
D['snapshot'] = {'state_dict follows the model': torch.equal(snap['weight'], layer.weight), 'deepcopy does not': not torch.equal(deep['weight'], layer.weight), 'requires_grad': snap['weight'].requires_grad}
# ---- .to
l = nn.Linear(2, 1); w = l.weight; r = l.to(torch.float64); t = torch.tensor([1., 2.]); D['to'] = {'returns the module itself': r is l, 'the same Parameter object': l.weight is w, 'dtype': str(w.dtype), 'tensor.to is the tensor': t.to(torch.float64) is t}
i = nn.Module(); i.m = nn.Buffer(torch.ones(2, dtype=torch.bool)); i.to(torch.float64); D['to']['a bool buffer after .to(float64)'] = str(i.m.dtype)
# ---- linear: the square trap; F.dropout
torch.manual_seed(0); l = nn.Linear(32, 32); h = torch.randn(4, 32); D['square'] = {'with .T': torch.allclose(h @ l.weight.T + l.bias, l(h), atol=1e-6), 'without': round((h @ l.weight + l.bias - l(h)).abs().max().item(), 4), 'not square': error(lambda: torch.tensor([1., 2., 3.]) @ nn.Linear(3, 2).weight)}
class FD(nn.Module):
    def forward(self, x): return F.dropout(x, 0.5)
f = FD().eval(); D['F.dropout after eval()'] = [int((f(torch.ones(1000)) == 0).sum()) for _ in range(3)]
# ---- tied: slopes of two uses are added
torch.manual_seed(0); a = Net['ModuleList'](); 
with torch.no_grad(): a.out.weight.copy_(a.table.weight)
b = copy.deepcopy(a); b.out.weight = b.table.weight
for q in (a, b): F.cross_entropy(q(x), y).backward()
s = a.table.weight.grad + a.out.weight.grad; k = divmod(torch.minimum(a.table.weight.grad.abs(), a.out.weight.grad.abs()).argmax().item(), 32); D['tied'] = {'entry': list(k), 'its slopes': [round(v, 5) for v in (a.table.weight.grad[k].item(), a.out.weight.grad[k].item(), b.table.weight.grad[k].item())], 'largest difference from the sum': (s - b.table.weight.grad).abs().max().item(), 'largest slope': s.abs().max().item(), 'numbers': [sum(p.numel() for p in q.parameters()) for q in (a, b)], 'state_dict entries': len(b.state_dict())}

# ---- Try it: what reaches an attribute, by the way it is stored
t = lambda: torch.zeros(2)
KINDS = {'nn.Parameter(torch.zeros(2))': lambda: nn.Parameter(t()), 'torch.zeros(2)': t, 'torch.zeros(2, requires_grad=True)': lambda: torch.zeros(2, requires_grad=True), 'nn.Buffer(torch.zeros(2))': lambda: nn.Buffer(t()), 'nn.Buffer(torch.zeros(2), persistent=False)': lambda: nn.Buffer(t(), persistent=False),
         'nn.Linear(2, 2)': lambda: nn.Linear(2, 2), '[nn.Linear(2, 2)]': lambda: [nn.Linear(2, 2)], 'nn.ModuleList([nn.Linear(2, 2)])': lambda: nn.ModuleList([nn.Linear(2, 2)]), '{"a": nn.Linear(2, 2)}': lambda: {'a': nn.Linear(2, 2)}, 'nn.ModuleDict({"a": nn.Linear(2, 2)})': lambda: nn.ModuleDict({'a': nn.Linear(2, 2)}),
         '[nn.Parameter(torch.zeros(2))]': lambda: [nn.Parameter(t())], 'nn.ParameterList([torch.zeros(2)])': lambda: nn.ParameterList([t()]), 'nn.Dropout(0.5)': lambda: nn.Dropout(.5), '[nn.Dropout(0.5)]': lambda: [nn.Dropout(.5)]}
def inside(v):                                                # every tensor and every module behind the attribute, however it is stored
    if isinstance(v, torch.Tensor): return [v], []
    if isinstance(v, nn.Module) and not isinstance(v, (nn.ModuleList, nn.ModuleDict, nn.ParameterList)): return list(v.parameters()) + list(v.buffers()), [v]
    T, M = [], []
    for u in (v.values() if hasattr(v, 'values') else v): a, b = inside(u); T += a; M += b
    return T, M
D['lab'] = {}
for k, make in KINDS.items():
    m = nn.Module(); m.a = make(); T, M = inside(m.a); r = {'params': [n for n, _ in m.named_parameters()], 'state': list(m.state_dict())}
    seen = {id(p) for p in m.parameters()}; assert len(seen) in (0, len(T)); m.to(torch.float64); T2, _ = inside(m.a); r['tensors'] = len(T); moved = [u.dtype == torch.float64 for u in T2]; assert len(set(moved)) <= 1; r['moves'] = all(moved) if T else None
    m.eval(); r['switched'] = all(not u.training for u in M) if M else None; D['lab'][k] = r

# ---- Advanced: the small GPT (units 107 to 110 of the root's page, 365 to 371 of lesson 12's page before the course, "Making training fast", 191 to 203 of "Tensors, the dispatcher and autograd")
from model import GPT, GPTConfig, make_model, get_batch
import safetensors, safetensors.torch as st
m = make_model(); sd = m.state_dict(); G = D['gpt'] = {'parameters': len(list(m.parameters())), 'state_dict': len(sd), 'numbers': sum(p.numel() for p in m.parameters()), 'numbers in state_dict': sum(v.numel() for v in sd.values()), 'modules': len(list(m.modules())), 'bytes': sum(p.nbytes for p in m.parameters()), 'bytes of the entries': sum(v.nbytes for v in sd.values()), 'safetensors': safetensors.__version__}
torch.save(sd, 'a.pt'); s2 = torch.load('a.pt'); G['file'] = os.path.getsize('a.pt'); G['one storage after torch.load'] = s2['tok.weight'].data_ptr() == s2['head.weight'].data_ptr()
G['save'] = error(lambda: st.save(sd))['error'].split('\n')[0].strip(); st.save_model(m, 'a.st'); f = safetensors.safe_open('a.st', 'pt'); G['save_model'] = {'entries': len(f.keys()), 'left out': [k for k in sd if k not in f.keys()], 'bytes': os.path.getsize('a.st')}
m2 = make_model(GPTConfig(seed=1)); st.load_model(m2, 'a.st'); G['load_model'] = {'tied': m2.head.weight is m2.tok.weight, 'equal': all(torch.equal(a, b) for a, b in zip(m.parameters(), m2.parameters()))}
bad = {k: v.clone() for k, v in sd.items()}; bad['tok.weight'].fill_(1); bad['head.weight'].fill_(2); m2.load_state_dict(bad); G['two values'] = m2.tok.weight[0, 0].item()
bad = dict(sd); bad['blocks.0.ln_1.weight'] = bad.pop('blocks.0.ln1.weight'); G['renamed'] = error(lambda: m2.load_state_dict(bad)); r = m2.load_state_dict(bad, strict=False); G['renamed, strict=False'] = [r.missing_keys, r.unexpected_keys]
ep = torch.export.export(make_model().eval(), (torch.zeros(2, 16, dtype=torch.long),)); G['torch.export parameters'] = len(ep.graph_signature.parameters)
G['file, another name'] = (torch.save(sd, 'model.pt'), os.path.getsize('model.pt'))[1]
def meta():
    with torch.device('meta'): return GPT(GPTConfig())
q = meta(); G['meta tied'] = q.head.weight is q.tok.weight; q.to_empty(device='cpu'); G['tied after to_empty'] = q.head.weight is q.tok.weight; q = meta(); q.load_state_dict(sd, assign=True); G['tied after assign=True'] = q.head.weight is q.tok.weight; G['tied after deepcopy'] = (lambda c: c.head.weight is c.tok.weight)(copy.deepcopy(m)); c = copy.deepcopy(m).to(torch.float64); G['tied after to'] = c.head.weight is c.tok.weight
q = make_model(GPTConfig(attn='manual')); G['mask'] = {'buffers': [n for n, _ in q.named_buffers()], 'in state_dict': any('mask' in k for k in q.state_dict())}
seen = []; hooks = [b.register_forward_hook(lambda mod, i, o: seen.append(round(o.std().item(), 4))) for b in m.blocks]; x, y = get_batch(GPTConfig()); m(x, y); G['hooks'] = list(seen); seen.clear(); m.blocks[0].forward(torch.zeros(1, 4, 256)); G['hook runs with .forward()'] = bool(seen); [h.remove() for h in hooks]
q = nn.Module(); q.table = nn.Parameter(torch.zeros(2))
def put(): q.table = torch.zeros(2)
D['tensor over a Parameter'] = error(put); q = nn.Module(); q.sub = nn.Linear(2, 1); q.own = nn.Parameter(torch.zeros(1)); D['order'] = [n for n, _ in q.named_parameters()]; q = nn.Linear(2, 1, bias=False); D['bias=False'] = {'names': [n for n, _ in q.named_parameters()], 'noted': {k: v is not None for k, v in q._parameters.items()}}
bn = nn.BatchNorm1d(4); D['batchnorm buffers'] = [n for n, _ in bn.named_buffers()]
# ---- review round 1
R = D['round 1'] = {}
def net_and_step(kind, dtype=None, when=None, steps=0):
    ns = program('puzzle', ('for step in range(300):', 'for step in range(0):'), *([] if kind == 'list' else [LIST]))[1]; net, opt = ns['net'], ns['optimiser']
    def step():
        x, y = [torch.from_numpy(a) for a in batches.batch()]; loss = nn.functional.cross_entropy(net(x), y); loss.backward(); opt.step(); opt.zero_grad(); return loss.item()
    return net, opt, step
for kind in ('list', 'ModuleList'):                              # the three lines of "Look what moves"
    net, opt, step = net_and_step(kind); before = net.layers[0].weight.clone(); step(); R['one step, ' + kind + ', equal'] = torch.equal(before, net.layers[0].weight)
net, opt, step = net_and_step('ModuleList'); ids = [id(p) for p in net.parameters()]; net.to(torch.float64); b = net.table.weight.clone(); l = [step() for _ in range(50)]
R['optimiser made before .to'] = {'same objects': ids == [id(p) for p in net.parameters()], 'moves': not torch.equal(b, net.table.weight), 'losses': [round(l[0], 4), round(l[-1], 4)]}
net, opt, step = net_and_step('ModuleList'); step(); net.to(torch.float64); R['after a step, then .to'] = {'memory': str(opt.state[net.table.weight]['exp_avg'].dtype), 'weight': str(net.table.weight.dtype), 'next step': error(step), 'remembers': [k for k, v in opt.state[net.table.weight].items() if v.shape == net.table.weight.shape]}
net, opt, step = net_and_step('ModuleList'); old = [id(p) for p in net.parameters()]; net.to('meta'); R['to meta, same objects'] = old == [id(p) for p in net.parameters()]
net, opt, step = net_and_step('list'); net.to(torch.float64); [l.to(torch.float64) for l in net.layers]; b = net.layers[0].weight.clone(); step(); R['list, layers moved by hand'] = {'error': None, 'unchanged': torch.equal(b, net.layers[0].weight)}
q = nn.Module(); q.i = nn.Buffer(torch.zeros(2, dtype=torch.int64)); q.f = nn.Buffer(torch.zeros(2)); q.to(torch.float64); R['buffers after .to(float64)'] = [str(q.i.dtype), str(q.f.dtype)]; q.f = torch.ones(2); R['plain tensor under a Buffer name'] = 'f' in dict(q.named_buffers())
class Shown(nn.Module):
    def __init__(self): super().__init__(); self.p = nn.Parameter(torch.zeros(2)); self.b = nn.Buffer(torch.zeros(2)); self.l = nn.Linear(2, 1)
R['print'] = str(Shown())
net, opt, step = net_and_step('ModuleList'); net.eval(); b = net.table.weight.clone(); step(); R['a step in eval() moves'] = not torch.equal(b, net.table.weight)
R['dropout 0.2 keeps as'] = sorted({round(v, 4) for v in nn.Dropout(0.2)(torch.ones(1000)).tolist()})
import weakref
t, o = nn.Embedding(43, 32), nn.Linear(32, 43); w = weakref.ref(o.weight); o.weight = t.weight; R["Linear's old table is gone"] = w() is None
q = meta(); q.load_state_dict(s2, assign=True); R['assign=True from a loaded file'] = {'tied': q.head.weight is q.tok.weight, 'same numbers': q.head.weight.data_ptr() == q.tok.weight.data_ptr(), 'parameters': len(list(q.parameters()))}
# ---- review round 2
R = D['round 2'] = {'other optimisers, a step, .to(float64), a step': {}}
for name, make in {'SGD, momentum': lambda p: torch.optim.SGD(p, lr=.01, momentum=.9), 'RMSprop': lambda p: torch.optim.RMSprop(p, lr=.01), 'Adagrad': lambda p: torch.optim.Adagrad(p, lr=.01), 'Adam': lambda p: torch.optim.Adam(p, lr=.01), 'AdamW': lambda p: torch.optim.AdamW(p, lr=.01)}.items():
    q = nn.Linear(3, 2); opt = make(q.parameters()); q(torch.ones(1, 3)).sum().backward(); opt.step(); opt.zero_grad(); q.to(torch.float64); q(torch.ones(1, 3, dtype=torch.float64)).sum().backward()
    R['other optimisers, a step, .to(float64), a step'][name] = {'error': error(opt.step).get('error'), 'memory': sorted({str(v.dtype) for v in opt.state[q.weight].values() if torch.is_tensor(v) and v.dim()})}
for where in (torch.float64, 'meta'): t, o = nn.Embedding(43, 32), nn.Linear(32, 43); o.weight = t.weight; q = nn.ModuleList([t, o]).to(where); R[f'tied after .to({where})'] = q[0].weight is q[1].weight
net = net_and_step('ModuleList')[0]; x = torch.from_numpy(batches.batch()[0]); R['shapes'] = [list(x.shape)]; h = net.table(x); R['shapes'].append(list(h.shape))
for l in net.layers: h = torch.relu(l(h)); R['shapes'].append(list(h.shape))
R['shapes'].append(list(net.out(h).shape)); a, b = nn.Linear(3, 4, bias=False), nn.Linear(4, 2, bias=False); z = torch.randn(5, 3); R['two in a row are one'] = torch.allclose(b(a(z)), z @ (b.weight @ a.weight).T, atol=1e-6)
row = net.out(h[:1])[0, 7]; R['score of 7 by row 7'] = torch.allclose(row, h[0] @ net.out.weight[7] + net.out.bias[7], atol=1e-5)
os.chdir(H); shutil.rmtree(work); json.dump(D, open(H + '/l4.json', 'w'), indent=1); print(json.dumps(D, indent=1))
