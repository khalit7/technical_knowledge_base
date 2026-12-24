"""What opcheck's four tests and gradcheck say about eight versions of the operator; prints one line of JSON. Run by measure.py."""
import json, warnings, torch
from torch import Tensor
warnings.simplefilter('ignore')
def make(name, body=lambda x: x * x, fake=torch.empty_like, rule=lambda ctx, g: g * 2 * ctx.saved_tensors[0]):
    def square(x: Tensor) -> Tensor: return body(x)
    op = torch.library.custom_op('grid::' + name, mutates_args=())(square)
    if fake: op.register_fake(fake)
    if rule: op.register_autograd(rule, setup_context=lambda ctx, inputs, output: ctx.save_for_backward(inputs[0]))
    return op
def writer(x):                                  # squares, and halves its input through NumPy without saying so
    y = x * x; n = x.detach().numpy(); n *= .5; return y
V = {'complete': make('a'), 'no fake kernel': make('b', fake=None), 'fake kernel with a wrong shape': make('c', fake=lambda x: x.new_empty(x.shape[:-1])), 'no rule': make('d', rule=None),
     'writes and does not say so': make('e', body=writer), 'half slope': make('f', rule=lambda ctx, g: g * ctx.saved_tensors[0]), 'rule returns None': make('g', rule=lambda ctx, g: None),
     'fake kernel with a wrong type': make('h', fake=lambda x: torch.empty_like(x, dtype=torch.float16))}
R = {}
for n, op in V.items():
    x = torch.tensor([[3., 5., -1.], [.5, 2., 7.]], requires_grad=True)
    r = {k: v if v == 'SUCCESS' else f'{type(v).__name__}: {v}' for k, v in torch.library.opcheck(op, (x,), raise_exception=False).items()}
    try: r['gradcheck'] = 'SUCCESS' if torch.autograd.gradcheck(op, (torch.tensor([3., 5.], dtype=torch.float64, requires_grad=True),)) else 'False'
    except Exception as e: r['gradcheck'] = f'{type(e).__name__}: {e}'
    R[n] = r
print(json.dumps(R))
