"""Sections 2 and 3, on the CPU: how many lists PyTorch has written after each of ten calls (counters of several kinds), and which changes of shape, dtype or value make it read again. Prints JSON."""
import json, torch
from model import GPTConfig, get_batch, make_model
n = 0
def count(graph, inputs):
    global n; n += 1; return graph
a = b = 0
def only_counted(x):
    global a; a += 1; return x * 3
def also_calculated(x):
    global b; b += 1; return x * b
class M(torch.nn.Module):
    def __init__(s): super().__init__(); s.k = 0
class CountedUp(M):
    def forward(s, x): s.k += 1; return x * 3
class Written(M):
    def forward(s, x): s.k = 5; return x * 3
class Buffer(torch.nn.Module):
    def __init__(s): super().__init__(); s.register_buffer('k', torch.tensor(0))
    def forward(s, x): s.k += 1; return x * 3
class NewBuffer(Buffer):      # the newer spelling: self.k += 1 then breaks the list (torch 2.16.0, inside Module.__setattr__)
    def __init__(s): torch.nn.Module.__init__(s); s.k = torch.nn.Buffer(torch.tensor(0))
O = {'counters': {}, 'shapes': {}}; buf = Buffer()
for name, f in (('global, only counted', only_counted), ('global, also in the calculation', also_calculated), ('self.k += 1', CountedUp()), ('self.k = 5', Written()), ('buffer', buf), ('nn.Buffer', NewBuffer())):
    c = torch.compile(f, backend=count); n, seen = 0, []
    for _ in range(10): c(torch.ones(4)); seen.append(n)
    O['counters'][name] = seen
O['buffer counted to'] = int(buf.k)
def shapes(name, f, make, S):
    global n
    torch._dynamo.reset(); c = torch.compile(f, backend=count); n, r = 0, []
    for s in S: m = n; c(*make(s)); r.append([str(s), n - m])
    O['shapes'][name] = r
line = lambda x: x * 3
shapes('one after the other', line, lambda s: [torch.ones(s)], [(8, 64), (4, 64), (5, 64), (4, 32), (6, 16), (7, 48), (1, 48), (1, 20), (6, 1), (0, 64)])
shapes('both at once', line, lambda s: [torch.ones(s)], [(8, 64), (4, 32), (6, 16), (8, 32)])
shapes('dimensions', line, lambda s: [torch.ones(s)], [(8,), (4,), (2, 4), (3, 5)])
shapes('dtype', line, lambda s: [torch.ones(4, dtype=getattr(torch, s))], ['float32', 'float64', 'float32'])
shapes('Python value', lambda x, k: x * k, lambda k: [torch.ones(4), k], [3, 4, 5, 3])
cfg = GPTConfig(); m = make_model(cfg); x, y = get_batch(cfg, 0)
shapes('small GPT', m, lambda s: [x[:s[0], :s[1]].clone(), y[:s[0], :s[1]].clone()], [(8, 64), (4, 64), (5, 64), (5, 32), (6, 48), (3, 16), (8, 64)])
print(json.dumps(O))
