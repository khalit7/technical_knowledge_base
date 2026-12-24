"""Small facts of the text that no printed program shows; prints one line of JSON. Run by measure.py."""
import json, warnings, torch, op_a, op_b
from page import batch, loss_of
from small import small_gpt
from norm import norm_gpt
F = {}; f = torch._C._dispatch_has_computed_kernel_for_dispatch_key; K = ('AutogradCPU', 'CPU', 'CUDA', 'Meta', 'SparseCPU')
def tell(fn):
    try: return str(fn())
    except Exception as e: return f'{type(e).__name__}: {e}'
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always'); F['gradcheck, right rule, float32'] = tell(lambda: torch.autograd.gradcheck(op_a.square, (torch.tensor([3., 5.], requires_grad=True),))); F['its warning'] = str(w[0].message)
def slopes(model):
    loss = loss_of(model, *batch(0)); loss.backward(); return loss.item(), {n: p.grad for n, p in model.named_parameters()}
for place, make in (('relu', small_gpt), ('norm', norm_gpt)):
    (la, a), (lb, b) = slopes(make(op_a.square)), slopes(make(op_b.square)); F[place] = {'loss': [round(la, 4), round(lb, 4)], 'tensors': len(a), 'length wrong / right': {n: round((b[n].norm() / a[n].norm()).item(), 4) for n in a}, 'exactly half': [n for n in a if torch.allclose(b[n] * 2, a[n], rtol=1e-4, atol=0)]}
import own_cpp
bare = torch.ops.cpp.square
F['bare'] = {'slots': {k: f('cpp::square', k) for k in K}, 'sparse': tell(lambda: bare(torch.tensor([0., 2.]).to_sparse())), 'whole numbers': tell(lambda: bare(torch.tensor([1, 2]))), 'meta': tell(lambda: bare(torch.ones(2, device='meta')))}
for place, make in (('relu', small_gpt), ('norm', norm_gpt)):
    for n, op in (('bare', bare), ('plain', own_cpp.plain.square_cpu)):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always'); l, g = slopes(make(op)); F[f'{n} in {place}'] = {'loss': round(l, 4), 'none': [k for k, v in g.items() if v is None], 'warnings': len(w)}
from whole_op import square
F['whole slots'] = {k: f('cpp::square', k) for k in K}
(la, a), (lb, b) = slopes(small_gpt(square)), slopes(torch.compile(small_gpt(square))); b = {k.replace('_orig_mod.', ''): v for k, v in b.items()}
F['really compiled'] = {'loss': [la, lb], 'largest difference of a slope': max((a[n] - b[n]).abs().max().item() for n in a), 'largest slope': max(v.abs().max().item() for v in a.values())}
F['same as x * x'] = max((a[n] - v).abs().max().item() for n, v in slopes(small_gpt(lambda x: x * x))[1].items())
print(json.dumps(F))
