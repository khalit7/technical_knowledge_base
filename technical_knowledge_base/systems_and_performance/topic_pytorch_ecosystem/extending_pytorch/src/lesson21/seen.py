"""Who sees what, and what opcheck lets through; prints one line of JSON. Run by measure.py. (Asked for by the expert review of 2026-12-24.)"""
import collections, json, warnings, torch, own_cpp
from torch.utils._python_dispatch import TorchDispatchMode
from page import batch, loss_of
from gpt import GPT
from small import Squared
raw = own_cpp.plain.square_cpu; R = {}
def tell(fn):
    try: return str(fn())
    except Exception as e: return f'{type(e).__name__}: {str(e).strip()[:300]}'
keep = lambda ctx, inputs, output: ctx.save_for_backward(inputs[0]); right = lambda ctx, g: g * 2 * ctx.saved_tensors[0]
def op(name, kernel, rule=right, fake=torch.empty_like):
    def f(x: torch.Tensor) -> torch.Tensor: return kernel(x)
    o = torch.library.custom_op('seen::' + name, mutates_args=())(f)
    if fake: o.register_fake(fake)
    if rule: o.register_autograd(rule, setup_context=keep)
    return o
def function(kernel):
    class F(torch.autograd.Function):
        @staticmethod
        def forward(ctx, x): ctx.save_for_backward(x); return kernel(x)
        backward = staticmethod(right)
    return F.apply
class Log(TorchDispatchMode):
    def __init__(self): super().__init__(); self.calls = []
    def __torch_dispatch__(self, f, types, args=(), kwargs=None): self.calls.append(str(f)); return f(*args, **(kwargs or {}))
names = lambda g: [getattr(n.target, '__name__', str(n.target)) for n in g.graph.nodes if n.op not in ('placeholder', 'output')]
def pieces(fn, x):
    P = []; torch._dynamo.reset(); y = torch.compile(fn, backend=lambda g, i: (P.append(names(g)), g)[1])(x); return P, y
numpy_square = lambda x: torch.from_numpy(x.detach().numpy() ** 2)
W = {'x * x in a function': lambda x: x * x, 'Function around x * x': function(lambda x: x * x), 'NumPy in a function': numpy_square, 'Function around NumPy': function(numpy_square),
     'C++ called directly': raw, 'Function around C++': function(raw), 'registered operator': op('cpp', raw), 'C++ operator, kernel only': torch.ops.cpp.square}
warnings.simplefilter('ignore'); R['who sees'] = {}
for n, fn in W.items():
    x = torch.tensor([3., 5.], requires_grad=True)
    with Log() as m: y = fn(x)
    r = {'mode': m.calls}; leaf = torch.tensor([3., 5.], requires_grad=True)
    P, y = pieces(lambda t: fn(t * 1) + 1, leaf); r['pieces'] = P; r['compiled'] = y.tolist()
    if y.requires_grad: y.sum().backward()
    r['slope, compiled'] = leaf.grad.tolist() if leaf.grad is not None else None
    class M(torch.nn.Module):
        def forward(self, t): return fn(t * 1) + 1
    for s in (False, True): r[f'export strict={s}'] = tell(lambda: names(torch.export.export(M(), (torch.tensor([3., 5.]),), strict=s).graph_module))
    R['who sees'][n] = r
# pieces of the small GPT by number of layers, C++ operator with its kernel only
R['layers'] = {}
for L in (2, 4, 6):
    torch.manual_seed(0); model = GPT(43, layers=L)
    for b in model.blocks: b.mlp = Squared(b.mlp, torch.ops.cpp.square)
    P = []; runs = collections.Counter(); torch._dynamo.reset()
    def count(g, inputs):
        i = len(P); P.append(names(g))
        def f(*a): runs[i] += 1; return g(*a)
        return f
    c = torch.compile(model, backend=count); loss_of(c, *batch(0)); R['layers'][L] = {'pieces': P, 'runs': [runs[i] for i in range(len(P))]}
# opcheck and gradcheck
d = lambda: (torch.tensor([3., 5.], dtype=torch.float64, requires_grad=True),)
def both(o):
    r = torch.library.opcheck(o, (torch.tensor([[3., 5., -1.], [.5, 2., 7.]], requires_grad=True),), raise_exception=False)
    return {**{k: v if v == 'SUCCESS' else f'{type(v).__name__}: {str(v)[:200]}' for k, v in r.items()}, 'gradcheck': tell(lambda: torch.autograd.gradcheck(o, d()))}
sq = lambda x: x * x; S = lambda ctx: ctx.saved_tensors[0]
R['rules'] = {'forgets g': both(op('nog', sq, lambda c, g: 2 * S(c))), 'zero': both(op('zero', sq, lambda c, g: g * 0)), 'minus': both(op('minus', sq, lambda c, g: -g * 2 * S(c))),
              'wrong shape': both(op('shape', sq, lambda c, g: (g * 2 * S(c)).sum())), 'random': both(op('rand', sq, lambda c, g: g * torch.rand_like(g))), 'rule in NumPy': both(op('nprule', sq, lambda c, g: torch.from_numpy(g.numpy() * 2 * S(c).numpy())))}
for n, k in (('input', lambda x: x), ('view', lambda x: x[:1])): R['returns its ' + n] = tell(lambda: op('ret_' + n, k, None, k)(torch.tensor([1., 2.])))
torch.library.register_fake('cpp::square')(torch.empty_like); R['C++ operator, fake kernel, no rule'] = both(torch.ops.cpp.square)
print(json.dumps(R))
