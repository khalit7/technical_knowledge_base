"""Everything that lesson 22 prints or counts, run on torch 2.16.0 without a GPU. Writes l22.json.   usage: python -B measure.py <empty folder for gpt.pt>
Every program in code/ is run as a file of its own, in that folder, with the course's model on PYTHONPATH; its output is what the page shows."""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); MODEL = os.path.normpath(H + '/../../../src/model'); RUN = os.path.abspath(sys.argv[1]); os.makedirs(RUN, exist_ok=True)
os.environ.update(CUDA_VISIBLE_DEVICES='', OMP_NUM_THREADS='4', PYTHONDONTWRITEBYTECODE='1', PYTHONPATH=f'{H}/code:{MODEL}')
sys.path[:0] = [H + '/code', MODEL]
import torch, torch.nn as nn, torch.nn.functional as F
assert torch.__version__.startswith('2.16.0'), torch.__version__
torch.set_num_threads(4); D = {'torch': torch.__version__, 'python': sys.version.split()[0], 'programs': {}}
for f in 'puzzle doors by_hand shell use train_gpt eight_gpt quiet save both count_gpt flops own_op fake no_formula'.split():
    r = subprocess.run([sys.executable, '-B', f'{H}/code/{f}.py'], capture_output=True, text=True, cwd=RUN); assert r.returncode == 0 and not r.stderr.strip(), (f, r.stderr)
    assert os.path.expanduser('~') not in r.stdout, f; D['programs'][f] = r.stdout.rstrip('\n')

from int8weight import Int8Weight, to_int8, aten
from torch.utils._python_dispatch import TorchDispatchMode
W = torch.tensor([[0.624, -1.27, 0.307, 0.052], [0.0513, 0.1, -0.254, 0.0]]); X = torch.tensor([[1., 2., 3., 4.]]); BIAS = torch.tensor([0.5, -0.5])
C = torch._C; EX = C._dispatch_tls_is_dispatch_key_excluded; K = C.DispatchKey

# four operators, added one at a time: which operator is missing next
D['grow'] = []; four = [aten.detach.default, aten.t.default, aten.addmm.default, aten.mm.default]
def fresh(cls):
    layer = nn.Linear(4, 2); layer.weight = nn.Parameter(cls.from_float(W), requires_grad=False); layer.bias = nn.Parameter(BIAS.clone()); return layer
for n in range(5):
    class Part(Int8Weight):
        @classmethod
        def __torch_dispatch__(cls, func, types, args=(), kwargs=None):
            if func not in four[:n]: raise NotImplementedError(str(func))
            return super().__torch_dispatch__(func, types, args, kwargs)
    where = 'nn.Parameter'
    try:
        layer = fresh(Part); where = 'forward'; x = X.clone().requires_grad_(); out = layer(x); where = 'backward'; out.sum().backward(); where = 'all'; err = ''
    except NotImplementedError as e: err = str(e)
    D['grow'].append([n, where, err])

# what sleeps while the class's own code runs; and a call with the shell still inside comes back
S = {}
class Look(Int8Weight):
    @classmethod
    def __torch_dispatch__(cls, func, types, args=(), kwargs=None):
        m = torch.ones(2, requires_grad=True); S[str(func)] = {'autograd asleep': EX(K.AutogradFunctionality), 'Python asleep': EX(K.Python), 'a new result has a note': (m * 2).grad_fn is not None}
        return super().__torch_dispatch__(func, types, args, kwargs)
class Again(Int8Weight):
    @classmethod
    def __torch_dispatch__(cls, func, types, args=(), kwargs=None): return func(*args, **(kwargs or {}))
x = X.clone().requires_grad_(); out = fresh(Look)(x); D['asleep'] = S; D['note'] = out.grad_fn.name()
try: Again.from_float(W).t(); D['again'] = None
except RecursionError as e: D['again'] = 'RecursionError'
D['autograd outside'] = EX(K.AutogradFunctionality)

# both ways, with the sign on the shell before and after; which calls leave a note; what computes a marked weight's slopes
class Signs(Int8Weight):
    @classmethod
    def __torch_dispatch__(cls, func, types, args=(), kwargs=None):
        r = super().__torch_dispatch__(func, types, args, kwargs); signs.append([str(func)] + [a.turned for a in args if isinstance(a, cls)] + ([r.turned] if isinstance(r, cls) else [])); return r
signs = []; layer = fresh(Signs); x = X.clone().requires_grad_(); signs = []; out = layer(x); D['signs forward'] = signs; signs = []; out.sum().backward(); D['signs back'] = signs; signs = []
D['note of t'] = [str(W.t().grad_fn), str(layer.weight.t().grad_fn), out.grad_fn.name()]
class Ops(TorchDispatchMode):
    def __torch_dispatch__(self, func, types, args=(), kwargs=None): ops.append([str(func), [type(a).__name__ for a in args if isinstance(a, torch.Tensor)]]); return func(*args, **(kwargs or {}))
layer = nn.Linear(4, 2); layer.weight = nn.Parameter(Int8Weight.from_float(W)); out = layer(X); D['marked t has a note'] = layer.weight.t().grad_fn is not None; ops = []
with Ops(): out.backward(torch.ones(1, 2))
D['slopes of the weight'] = [ops, type(layer.weight.grad).__name__]
from torch.distributed.tensor import DTensor
D['DTensor upper door shut'] = DTensor.__torch_function__ is C._disabled_torch_function_impl

# grad modes: what arrives, and that the numbers agree
D["arrives"] = {}; seen = []
class Names(Int8Weight):
    @classmethod
    def __torch_dispatch__(cls, func, types, args=(), kwargs=None): seen.append(str(func)); return super().__torch_dispatch__(func, types, args, kwargs)
layer = fresh(Names)
import contextlib
for name, ctx in (('training', contextlib.nullcontext()), ('no_grad', torch.no_grad()), ('inference_mode', torch.inference_mode())):
    seen = []
    with ctx: out = layer(X)
    D['arrives'][name] = [seen, out.tolist()]
seen = []
with torch.no_grad():
    try: F.linear(X, layer.weight); err = ''
    except NotImplementedError as e: err = str(e)
D['no bias'] = [seen, err]
class Both(Int8Weight):                                     # the exercise's answer: the turned weight in a plain product
    @classmethod
    def __torch_dispatch__(cls, func, types, args=(), kwargs=None):
        if func is aten.mm.default and isinstance(args[1], cls) and args[1].turned:
            x, w = args; return (x @ w.small.float().t()) * w.scale
        return super().__torch_dispatch__(func, types, args, kwargs)
D['no bias, repaired'] = F.linear(X, Both.from_float(W)).tolist()

# factors given in words (beta, alpha): refused; the upper door is shut by PyTorch itself; two modes, one inside the other; a write that rounds away; autocast
D['factors'] = {}
for k in ({'beta': 0}, {'alpha': 2}):
    try: torch.addmm(BIAS, X, fresh(Int8Weight).weight.t(), **k); r = None
    except NotImplementedError as e: r = str(e)
    D['factors'][str(k)] = [r, torch.addmm(BIAS, X, W.t(), **k).tolist()]
D['upper shut by itself'] = Int8Weight.__torch_function__ is C._disabled_torch_function_impl and '__torch_function__' not in open(H + '/code/int8weight.py').read()
class Say(TorchDispatchMode):
    def __init__(self, n): super().__init__(); self.n = n
    def __torch_dispatch__(self, func, types, args=(), kwargs=None): heard.append([self.n, str(func)]); return func(*args, **(kwargs or {}))
heard = []; layer = fresh(Int8Weight)
with Say('outer'), Say('inner'): layer(X)
D['two modes'] = heard
try:
    with torch.autocast('cpu', torch.bfloat16): layer(X)
    D['autocast'] = None
except NotImplementedError as e: D['autocast'] = str(e)
from quiet import Quiet
sq = torch.tensor([[1., 2.], [3., 5.]]); qs = Quiet.from_float(sq); D['quiet, turned'] = [qs.t().sum(0).tolist(), sq.t().sum(0).tolist()]; qs[0].zero_(); D['quiet, write into a row'] = qs.small[0].tolist()
try: torch.ones(1, 4) @ torch.ones(4, 2, dtype=torch.int8); D['mixed'] = [None]
except RuntimeError as e: D['mixed'] = [str(e)]
D['mixed'].append(str((torch.ones(2) * torch.ones(2, dtype=torch.int8)).dtype))

# other operators that a user meets; Parameter; rounding
layer = fresh(Int8Weight); D['refused'] = {}
import copy
for name, f in {'print(w)': lambda: str(layer.weight), 'w[0]': lambda: layer.weight[0], 'layer.half()': lambda: layer.half(), 'copy.deepcopy(layer)': lambda: copy.deepcopy(layer), 'F.embedding': lambda: F.embedding(torch.tensor([1]), layer.weight), 'w.mul_(0.5)': lambda: layer.weight.mul_(0.5), "layer.to('cpu')": lambda: layer.to('cpu')}.items():
    try: f(); D['refused'][name] = None
    except NotImplementedError as e: D['refused'][name] = str(e).split()[-1]
p = nn.Parameter(W.clone()); D['Parameter'] = {'keys': str(C._dispatch_keys(p)), 'plain keys': str(C._dispatch_keys(W)), 'subclass': issubclass(nn.Parameter, torch.Tensor), 'upper shut': nn.Parameter.__torch_function__ is C._disabled_torch_function_impl, 'lower own': nn.Parameter.__torch_dispatch__ is not torch.Tensor.__torch_dispatch__, 'of Int8Weight': [type(layer.weight).__name__, isinstance(layer.weight, nn.Parameter)], 'nbytes': layer.weight.nbytes}
one = W.abs().max() / 127; q = (W / one).round(); w8 = Int8Weight.from_float(W); D['one scale'] = {'row 2': q[1].tolist(), 'error': (W - q * one).abs().amax(1).tolist(), 'error, a scale a row': (W - w8.small * w8.scale[:, None]).abs().amax(1).tolist()}
D['whole numbers'] = (X @ w8.small.float().t()).tolist()

# saving
f = RUN + '/layer.pt'; torch.save(layer.state_dict(), f); D['save'] = {}
try: torch.load(f)
except Exception as e: D['save']['plain load'] = [type(e).__name__, 'int8weight.Int8Weight' in str(e)]
with torch.serialization.safe_globals([Int8Weight]): got = torch.load(f)
D['save']['allowed'] = [type(got['weight']).__name__, torch.equal(got['weight'].small, layer.weight.small)]
new = nn.Linear(4, 2)
try: new.load_state_dict(got)
except RuntimeError as e: D['save']['load_state_dict'] = 'aten.copy_.default' in str(e)
new.load_state_dict(got, assign=True); D['save']['assign'] = type(new.weight).__name__

# the small GPT: parameters that get slopes, FLOPs one way, with attention written out, under inference_mode, with 8-bit weights
from model import GPTConfig, get_batch, make_model
from torch.utils.flop_counter import FlopCounterMode
from counter import Multiplications
cfg = GPTConfig(); m = make_model(cfg); x, y = get_batch(cfg, 0); G = D['gpt'] = {}
def flops(f):
    with FlopCounterMode(display=False) as c: r = f()
    return c.get_total_flops(), {str(k): v for k, v in c.get_flop_counts()['Global'].items()}, r
G['forward'], G['forward by op'], (_, loss) = flops(lambda: m(x, y)); G['backward'], G['backward by op'], _ = flops(loss.backward)
with torch.inference_mode(): G['inference_mode'] = flops(lambda: m(x, y))[0]
with torch.inference_mode(), Multiplications() as c: m(x, y)
G['inference_mode, our counter'] = [c.total, 'aten.linear.default' in c.unknown]
mm = make_model(GPTConfig(attn='manual')); G['manual'] = flops(lambda: mm(x, y)[1].backward())[:2]
for b in m.blocks:
    for layer in (b.attn.qkv, b.attn.proj, b.mlp.fc, b.mlp.proj): to_int8(layer)
m.zero_grad(); o = flops(lambda: m(x, y)[1]); o2 = flops(o[2].backward); G['8 bits, forward and back'] = [o[0], o2[0], o2[1]]; G['parameters'] = len(list(m.parameters())); G['with slopes'] = sum(q.grad is not None for q in m.parameters()); G['forward, 8 bits'] = flops(lambda: m(x, y))[0]
# copies in float32: how many bytes in all, and how many at one time (the storage lives until the product is done)
from torch.multiprocessing.reductions import StorageWeakRef
real = torch.Tensor.float; made = []; most = 0
def spy(t):
    global most
    r = real(t)
    if t.dtype == torch.int8: made.append([StorageWeakRef(r.untyped_storage()), r.nbytes]); most = max(most, sum(b for s, b in made if not s.expired()))
    return r
torch.Tensor.float = spy
with torch.no_grad(): m(x, y)
torch.Tensor.float = real; G['float32 copies'] = {'made': sum(b for _, b in made), 'at one time': most, 'left': sum(b for s, b in made if not s.expired())}
small_flops = {}
l2 = nn.Linear(4, 2)
for need in (False, True): o = l2(torch.ones(1, 4, requires_grad=need)).sum(); small_flops[f'way back, x marked {need}'] = flops(o.backward)[0]
small_flops['mv'] = flops(lambda: torch.mv(torch.ones(2, 4), torch.ones(4)))[0]; small_flops['dot'] = flops(lambda: torch.dot(torch.ones(4), torch.ones(4)))[0]; small_flops['mm'] = flops(lambda: torch.mm(torch.ones(2, 4), torch.ones(4, 1)))[0]; D['small flops'] = small_flops
G['shell bytes'] = sum(q.nbytes for q in m.parameters()); G['rows'] = sum(q.shape[0] for q in m.parameters() if isinstance(q, Int8Weight)); G['8-bit numbers'] = sum(q.small.nbytes for q in m.parameters() if isinstance(q, Int8Weight))

# operators of our own: no warning either
import warnings
@torch.library.custom_op('lesson22m::twice', mutates_args=())
def twice(a: torch.Tensor) -> torch.Tensor: return a * 2
with warnings.catch_warnings(record=True) as w, FlopCounterMode(display=False, skip_unsupported=True) as c: warnings.simplefilter('always'); twice(torch.ones(2))
D['own operator'] = {'flops': c.get_total_flops(), 'named as unsupported': dict(c.get_unsupported_ops()), 'warnings': len(w)}
json.dump(D, open(H + '/l22.json', 'w'), indent=1); print(json.dumps({k: v for k, v in D.items() if k != 'programs'}, indent=0)[:6000])
