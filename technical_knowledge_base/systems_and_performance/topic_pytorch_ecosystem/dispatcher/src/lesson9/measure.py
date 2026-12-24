"""Everything that lesson 9 prints or counts, run on torch 2.16.0 without a GPU. Writes l9.json.   usage: python -B measure.py
Every program in code/ is run as a file of its own (gpt.py needs the course's model on PYTHONPATH, set here); its output is what the page shows."""
import json, os, subprocess, sys
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); MODEL = os.path.normpath(H + '/../../../src/model')
os.environ.update(CUDA_VISIBLE_DEVICES='', OMP_NUM_THREADS='4', PYTHONDONTWRITEBYTECODE='1', PYTHONPATH=f'{H}/code:{MODEL}')
sys.path[:0] = [H + '/code', MODEL]
import torch
assert torch.__version__.startswith('2.16.0'), torch.__version__
D = {'torch': torch.__version__, 'python': sys.version.split()[0], 'programs': {}}
for f in sorted(os.listdir(H + '/code')):
    if not f.endswith('.py') or f in ('watch.py', 'stops.py'): continue                  # the two helpers print nothing
    r = subprocess.run([sys.executable, '-B', f'{H}/code/{f}'], capture_output=True, text=True); assert r.returncode == 0 and not r.stderr.strip(), (f, r.stderr)
    assert '/home/' not in r.stdout, f; D['programs'][f[:-3]] = r.stdout.rstrip('\n')

C = torch._C


def slot(op, key):
    for line in C._dispatch_dump_table(op).splitlines():
        if line.startswith(key + ':'): return line.rsplit('[', 1)[1][:-1]
    return 'empty'


err = {}
def fails(name, f):
    try: f(); err[name] = None
    except Exception as x: err[name] = f'{type(x).__name__}: ' + str(x).split('\n')[0]
whole = torch.tensor([0, 2, 1]); sparse = torch.tensor([0., 2., 1.]).to_sparse(); two = torch.tensor([1., 2.])
fails('softmax sparse', lambda: torch.softmax(sparse, 0)); fails('softmax whole', lambda: torch.softmax(whole, 0)); fails('gelu whole', lambda: torch.nn.functional.gelu(whole)); fails('sigmoid sparse', lambda: torch.sigmoid(sparse))
D['errors'] = err
# which dtypes the CPU kernels of add and _softmax take
D['dtypes'] = {}
for name in ['float16', 'bfloat16', 'float32', 'float64', 'int8', 'int16', 'int32', 'int64', 'uint8', 'uint16', 'uint32', 'uint64', 'bool', 'complex64', 'complex128']:
    t = torch.ones(3).to(getattr(torch, name)); r = []
    for f in (lambda: t + t, lambda: torch.softmax(t, 0)):
        try: f(); r.append(True)
        except NotImplementedError: r.append(False)
    D['dtypes'][name] = r
# the slots of the lesson's tables
D['slots'] = {o: {k: slot('aten::' + o, k) for k in ['AutogradCPU', 'SparseCPU', 'CUDA', 'CPU']} for o in ['add.Tensor', 'relu', '_softmax', 'softmax.int', 't', 'linear', 'addmm', 'cross_entropy_loss', '_log_softmax', 'nll_loss_forward']}
D['passed over'] = [l for l in C._dispatch_dump_table('aten::add.Tensor').splitlines() if l.startswith('ADInplaceOrView')][0].split(' at ')[0]
D['filled slots of add.Tensor'] = len(C._dispatch_dump_table('aten::add.Tensor').strip().splitlines())
ops = [n for n in C._dispatch_get_all_op_names() if n.startswith('aten::')]
D['slot kinds'] = {k: dict(Counter(slot(o, k) for o in ops)) for k in ['CPU', 'CUDA', 'SparseCPU', 'AutogradCPU']}
# a dense tensor with a sparse one
D['dense + sparse'] = {'keys': str(C._dispatch_keys(two) | C._dispatch_keys(torch.tensor([0., 2.]).to_sparse())), 'value': (two + torch.tensor([0., 2.]).to_sparse()).tolist(), 'relu sparse': torch.relu(sparse).to_dense().tolist()}
with torch.inference_mode(): D['inference grad_fn'] = str((torch.ones(2) + 1).grad_fn)
# when the note arrives: not there yet after the CPU kernel (inside the mode), there when the call returns
from torch.utils._python_dispatch import TorchDispatchMode
class Note(TorchDispatchMode):
    def __torch_dispatch__(self, f, types, args=(), kwargs=None): r = f(*args, **(kwargs or {})); seen.append(str(r.grad_fn)); return r
seen = []; w, ten = torch.tensor([1., 2.], requires_grad=True), torch.tensor([10., 20.])
with Note(): r = w + ten
D['note'] = [seen, r.grad_fn.name()]
D['old names'] = {n: torch.ones(1, dtype=getattr(torch, n)).type().split('.')[1] for n in ['float32', 'float64', 'float16', 'int64', 'int32', 'uint8', 'bool']}
D['sparse softmax'] = torch.sparse.softmax(sparse, 0).values().tolist()
# what a mode sees in the small GPT, under each switch, and the shapes of the matrix products
from model import GPTConfig, get_batch, make_model
from watch import Watch
cfg = GPTConfig(); m = make_model(cfg); x, y = get_batch(cfg, step=0); D['gpt'] = {}
def count(name, f):
    with Watch() as w: r = f()
    D['gpt'][name] = {'calls': len(w.names), 'by name': dict(Counter(w.names).most_common())}; return r
loss = count('forward', lambda: m(x, y))[1]; count('backward', loss.backward)
with torch.no_grad(): count('no_grad', lambda: m(x, y))
with torch.inference_mode(): count('inference_mode', lambda: m(x, y))
D['gpt']['linear layers'] = sum(isinstance(k, torch.nn.Linear) for k in m.modules()); D['gpt']['with bias'] = sum(isinstance(k, torch.nn.Linear) and k.bias is not None for k in m.modules())
same = {}                                   # which operators give back the storage of their first tensor
class Same(TorchDispatchMode):
    def __torch_dispatch__(self, f, types, args=(), kwargs=None):
        r = f(*args, **(kwargs or {})); o = r[0] if isinstance(r, (tuple, list)) else r; a = args[0] if args and torch.is_tensor(args[0]) else None
        same.setdefault(str(f), []).append(a is not None and o.untyped_storage().data_ptr() == a.untyped_storage().data_ptr()); return r
with Same(): m(x, y)
D['gpt']['same storage'] = {k: [sum(v), len(v)] for k, v in same.items()}
with Watch() as w: torch.nn.functional.linear(torch.ones(2, 8, 3), torch.ones(5, 3), torch.ones(5))
D['linear, three dimensions'] = w.names
# ---- round 1: what a mode does not see, and what it adds. Counted without a mode, by the profiler
from torch.profiler import profile, ProfilerActivity
def prof(f):
    with profile(activities=[ProfilerActivity.CPU]) as p: r = f()
    return r, Counter(e.name for e in p.events() if e.name.startswith('aten::'))
m = make_model(cfg); r, there = prof(lambda: m(x, y)); _, back = prof(r[1].backward); r = m(x, y); _, again = prof(r[1].backward)
D['profiler'] = {'forward, all aten events': sum(there.values()), 'detach forward': there['aten::detach'], 'detach backward': back['aten::detach'], 'detach, second backward': again['aten::detach'], 'add_, second minus first': again['aten::add_'] - back['aten::add_'], 'parameters': len(list(m.parameters()))}
# shapes of the 17 sums, the 9 adds and the 4 cats of the way back
class Shapes(TorchDispatchMode):
    def __torch_dispatch__(self, f, types, args=(), kwargs=None):
        r = f(*args, **(kwargs or {}))
        if str(f).split('.')[1] in ('sum', 'add', 'cat'): shp.append([str(f).split('.')[1], [list(a.shape) for a in (args[0] if isinstance(args[0], (tuple, list)) else args[:1])], list(r.shape)])
        return r
shp = []; m = make_model(cfg); loss = m(x, y)[1]
with Shapes(): loss.backward()
D['way back shapes'] = shp
# inference_mode: the keys stay on a tensor made outside; the thread switches autograd off
with torch.inference_mode(): D['outside tensor, inside the mode'] = str(C._dispatch_keys(two))
D['slots']['cudnn_convolution'] = {k: slot('aten::cudnn_convolution', k) for k in ['AutogradCPU', 'SparseCPU', 'CUDA', 'CPU']}
D['743 minus 740'] = [o for o in ops if slot(o, 'SparseCPU') == 'math kernel' and slot(o, 'CPU') != 'math kernel']
# a call of softmax: what a mode sees in training and under inference_mode; and its note
t = torch.tensor([0., 2., 1.], requires_grad=True)
with Watch() as w: r = torch.softmax(t, 0)
with torch.inference_mode(), Watch() as w2: torch.softmax(t, 0)
with Watch() as w3: t + 1
D['softmax'] = {'mode': w.names, 'mode, inference_mode': w2.names, 'note': r.grad_fn.name(), 'x + 1': w3.names, 'passed': [l for l in C._dispatch_dump_table('aten::_softmax').splitlines() if l.startswith('ADInplaceOrView')][0].split(' at ')[0]}
# ADInplaceOrView's own kernels, by schema
kinds = Counter()
for o in ops:
    if slot(o, 'ADInplaceOrView') == 'backend fallback': continue
    nm, ov = (o.split('::')[1].split('.') + [''])[:2]; mut = [a for a in C._get_schema('aten::' + nm, ov).arguments if a.alias_info and a.alias_info.is_write]
    kinds['out' if any(a.is_out for a in mut) else 'in place' if mut else 'view'] += 1
D['ADInplaceOrView'] = dict(kinds)
# two own operators without an autograd kernel
import warnings
def own(name, f):
    lib = torch.library.Library('l9' + name, 'DEF'); lib.define('f(Tensor x) -> Tensor'); lib.impl('f', f, 'CPU'); LIBS.append(lib); t = torch.ones(3, requires_grad=True)
    with warnings.catch_warnings(record=True) as ws: warnings.simplefilter('always'); getattr(torch.ops, 'l9' + name).f(t).sum().backward()
    return {'grad': None if t.grad is None else t.grad.tolist(), 'warned': any('an autograd kernel was not registered' in str(v.message) for v in ws)}
LIBS = []; D['own operator'] = {'python': own('py', lambda t: t * 3), 'numpy': own('np', lambda t: torch.from_numpy(t.detach().numpy() * 3))}
# autocast: two forwards in one block
D['autocast casts, two forwards in one block'] = []
with torch.no_grad(), torch.autocast('cpu', dtype=torch.bfloat16):
    for _ in range(2):
        with Watch() as w: m(x, y)
        D['autocast casts, two forwards in one block'].append(w.names.count('aten._to_copy.default'))
# which tensors are cast in the first forward only, and two separate blocks
class Cast(TorchDispatchMode):
    def __torch_dispatch__(self, f, types, args=(), kwargs=None):
        if str(f) == 'aten._to_copy.default': cast.append(any(args[0] is p for p in ps))
        return f(*args, **(kwargs or {}))
ps = list(m.parameters()); D['casts of parameters, others'] = []; D['autocast casts, a new block each'] = []
with torch.no_grad(), torch.autocast('cpu', dtype=torch.bfloat16):
    for _ in range(2):
        cast = []
        with Cast(): m(x, y)
        D['casts of parameters, others'].append([sum(cast), len(cast) - sum(cast)])
for _ in range(2):
    with torch.no_grad(), torch.autocast('cpu', dtype=torch.bfloat16), Watch() as w: m(x, y)
    D['autocast casts, a new block each'].append(w.names.count('aten._to_copy.default'))
# round 2: the place of the mode, and who is asleep while it runs
K = C.DispatchKey; D['order of keys'] = {k: int(getattr(K, k)) for k in ['Dense', 'Sparse', 'Python', 'ADInplaceOrView', 'AutogradFunctionality', 'AutocastCPU']}
class Rule(TorchDispatchMode):
    def __torch_dispatch__(self, f, types, args=(), kwargs=None):
        asleep.append([str(f), C._dispatch_tls_is_dispatch_key_excluded(K.AutogradFunctionality), C._len_torch_dispatch_stack()]); return f(*args, **(kwargs or {}))
asleep = []; table = torch.ones(3, 2, requires_grad=True); row = torch.tensor([1]); three = torch.ones(3)
D['autograd asleep outside a mode'] = C._dispatch_tls_is_dispatch_key_excluded(K.AutogradFunctionality)
with Rule(): on = [C._len_torch_dispatch_stack(), 'Python' in str(C._dispatch_tls_local_include_set())]; torch.softmax(three, 0); torch.nn.functional.embedding(row, table)
D['while the mode runs: autograd asleep, modes on'] = asleep; D['while the mode is on: modes on, key on the list'] = on
class Loop(TorchDispatchMode):                 # switched on again inside: now it does run in a circle
    n = 0
    def __torch_dispatch__(self, f, types, args=(), kwargs=None):
        Loop.n += 1
        if Loop.n > 5: return f(*args, **(kwargs or {}))
        with self: return f(*args, **(kwargs or {}))
with Loop(): torch.softmax(torch.ones(3), 0)
D['switched on again inside'] = Loop.n
D['embedding, profiler'] = [k for k in prof(lambda: torch.nn.functional.embedding(row, table))[1] if k in ('aten::embedding', 'aten::index_select')]
class Outer(Watch): pass
with Outer() as o, Watch() as i: torch.relu(three)
D['two modes'] = [o.names, i.names]
v = torch.tensor([1., 2.], requires_grad=True); u = v * 1
with Watch() as w: u.sin_()
u.sum().backward(); D['sin_'] = {'mode': w.names, 'slopes right': torch.allclose(v.grad, torch.cos(v.detach()))}
import threading
seen_by = []
with torch.inference_mode(): th = threading.Thread(target=lambda: seen_by.append(torch.is_inference_mode_enabled())); th.start(); th.join(); seen_by.append(torch.is_inference_mode_enabled())
D['inference_mode, other thread and this one'] = seen_by
eye = torch.eye(3).to_sparse(); eye.t(); fails('split sparse', lambda: eye.split(1)); D['slots']['split.Tensor'] = {'SparseCPU': slot('aten::split.Tensor', 'SparseCPU')}; D['slots']['scaled_dot_product_attention'] = {'CPU': slot('aten::scaled_dot_product_attention', 'CPU')}
D['slot of t, sparse'] = slot('aten::t', 'SparseCPU'); D['sin of whole numbers'] = str(torch.sin(whole).dtype)
class After(TorchDispatchMode):                # which call stands before each detach of the forward pass
    def __torch_dispatch__(self, f, types, args=(), kwargs=None): order.append(str(f)); return f(*args, **(kwargs or {}))
order = []
with After(): m(x, y)
D['before each detach'] = [order[i - 1] for i, n in enumerate(order) if n == 'aten.detach.default']
# ShowTypes on the whole GPT, there and back
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()) as o:
    from types_seen import ShowTypes
    o.truncate(0); o.seek(0)
    with ShowTypes(): m(x, y)[1].backward()
D['ShowTypes on the GPT'] = {'lines': len(o.getvalue().splitlines()), 'types': sorted({l.split()[-1] for l in o.getvalue().splitlines()})}
s = json.dumps(D, indent=1); assert '/home/' not in s; open(H + '/l9.json', 'w').write(s); print(s)
