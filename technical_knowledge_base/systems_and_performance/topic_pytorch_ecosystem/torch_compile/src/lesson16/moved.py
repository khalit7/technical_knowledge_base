"""Called by on_card.py: .to("cuda") before and after the first call of a compiled layer; how many readings in all, and is it still the same object with the same Parameter? One JSON line."""
import json, torch
n = 0
def count(g, i):
    global n; n += 1; return g
R = {}
for name in ('wrapped', 'in place'):
    for when in ('before', 'after'):
        torch._dynamo.reset(); n = 0      # without reset() a version kept from the case before would fit
        m = torch.nn.Linear(4, 4); x = torch.ones(2, 4); p = m.weight; f = torch.compile(m, backend=count) if name == 'wrapped' else m
        if name == 'in place': m.compile(backend=count)
        if when == 'after': f(x)
        a = n; g = f.to('cuda'); [f(x.cuda()) for _ in range(2)]
        R[f'{name}, moved {when} the first call'] = {'readings before the move': a, 'in all': n, 'same object': g is f, 'same Parameter': m.weight is p, 'device': m.weight.device.type}
print('JSON ' + json.dumps(R))
