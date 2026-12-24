"""Lesson 10. An in-place change overwrites a number that backward still needs."""
import torch
import by_hand

table = torch.tensor(by_hand.SCORES, requires_grad=True)
e = table.exp()                     # backward of exp needs its result
total = e.sum(-1, keepdim=True)
e /= total                          # in place: the result is gone
loss = -e[0, 0].log()
try:
    loss.backward()
except RuntimeError as err:
    print(type(err).__name__ + ':', err)
else:
    raise AssertionError('no error')
e = table.exp()
e = e / e.sum(-1, keepdim=True)     # a new tensor
(-e[0, 0].log()).backward()
print("without the in-place change, slopes of row 'e':", [round(v, 4) for v in table.grad[0].tolist()])
