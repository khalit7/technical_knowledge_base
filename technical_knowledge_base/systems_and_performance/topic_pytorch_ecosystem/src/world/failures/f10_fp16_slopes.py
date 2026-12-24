"""Lesson 14. Slopes that are too small for 16 bits become zero; scaling the loss brings them back."""
import torch
from stage1_tensors import chars, ids

print('smallest number above zero in float16:', torch.tensor([1], dtype=torch.int16).view(torch.float16).item(), '  in float32:', torch.tensor([1], dtype=torch.int32).view(torch.float32).item())
x, y = ids[:1024].view(1, 1024), ids[1:1025].view(1, 1024)


def slopes(dtype, scale=1.):
    """The table's slopes, with the backward pass in this dtype. The table starts from small random scores."""
    table = torch.randn(43, 43, generator=torch.Generator().manual_seed(0)).mul(4).to(dtype).requires_grad_()
    scores = table[x]
    loss = torch.nn.functional.cross_entropy(scores.view(-1, 43).float(), y.view(-1))      # the loss itself in 32 bits, as autocast does
    (loss * scale).backward()
    return table.grad.float() / scale


exact = slopes(torch.float32)
for name, g in (('float32', exact), ('float16', slopes(torch.float16)), ('float16, loss x 1024', slopes(torch.float16, 1024.)), ('bfloat16', slopes(torch.bfloat16))):
    lost = ((g == 0) & (exact != 0)).sum().item()
    print(f'{name:22s} slopes that became zero: {lost:4d} of {(exact != 0).sum().item()}')
