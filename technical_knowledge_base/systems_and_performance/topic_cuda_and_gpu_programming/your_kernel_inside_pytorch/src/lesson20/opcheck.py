"""PyTorch's own test of registered operators, and square on tensors that are not side by side."""
import torch, mine
d = torch.tensor([3., 5.], dtype=torch.float64, device='cuda', requires_grad=True); s = torch.randn(4, 64, 64, device='cuda', requires_grad=True)
for name, op, args in (('square', mine.square, (d,)), ('softmax', mine.softmax, (s, .125))): print(name, *(f'{k} {v}' for k, v in torch.library.opcheck(op, args).items()), sep='\n  ')
x = torch.arange(12., device='cuda').view(3, 4)
for name, t in (('every second column', x[:, ::2]), ('exchanged', x.t()), ('a row repeated', x[:1].expand(5, 4))): print(name, torch.equal(mine.square(t), t * t))
first = torch.ops.first; from build import load_mine; load_mine('first', 'first.cu'); print('the first bridge, exchanged', torch.equal(first.square(x.t()), x.t() ** 2))
b = torch.zeros(1000, device='cuda'); side = torch.cuda.Stream(); w = torch.ones(1024, 1024, device='cuda'); bad = 0
with torch.cuda.stream(side):
    for k in range(1, 201): w @ w; b.fill_(k); y = first.square(b); torch.cuda.synchronize(); bad += bool((y != k * k).any())
print('the first bridge behind a matmul of 1024 in a side stream: wrong rounds', bad, 'of 200')
