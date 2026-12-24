"""Three claims of sections 4 and 6: a write that shows only with large numbers, a kernel that computes another thing with a fitting rule, a missing type hint. One line of JSON. Run by measure.py."""
import json, torch; from torch import Tensor
def make(name, body, small):
    def f(x: Tensor) -> Tensor: return body(x)
    op = torch.library.custom_op('q::' + name, mutates_args=())(f); op.register_fake(torch.empty_like)
    op.register_autograd(lambda ctx, g: g * small(ctx.saved_tensors[0]), setup_context=lambda ctx, inputs, output: ctx.save_for_backward(inputs[0])); return op
def big(x):
    y = x * x; n = x.detach().numpy(); n[n > 100] = 0; return y
b, c = make('big', big, lambda x: 2 * x), make('cube', lambda x: x * x * x, lambda x: 3 * x * x); R = {}
for v in (3., 300.): R[f'writes above 100, input {v:.0f}'] = str(torch.library.opcheck(b, (torch.tensor([v, 5.], requires_grad=True),), raise_exception=False)['test_schema'])
x = torch.tensor([3., 5.], dtype=torch.float64, requires_grad=True); R['cube'] = [torch.library.opcheck(c, (x,)), torch.autograd.gradcheck(c, (x,))]
try: torch.library.custom_op('q::nohint', mutates_args=())(lambda x: x)
except ValueError as e: R['no hint'] = str(e)
def square(x: Tensor) -> Tensor: return x * x
s = torch.library.custom_op('shop::square', mutates_args=())(square)
try: s(torch.tensor([3., 5.], requires_grad=True)).sum().backward()
except RuntimeError as e: R['no rule'] = str(e)
print(json.dumps(R))
