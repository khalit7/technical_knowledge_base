"""What needs a graphics card: an update between two backward() calls with fused=True and without, and the order in which backward() runs the nodes of one block
of the small GPT, on the CPU and on the card. Writes card.json (torch 2.16.0+cu132).
The card.json here (RTX 5090, 2026-12-24) was written by the review's script with the same tests; this is its tidied form, tried on the CPU only because the card was busy.   CUDA_VISIBLE_DEVICES=0 python -B lesson10/card.py"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../../src/model'); sys.dont_write_bytecode = True
import torch, torch.nn.functional as F
from torch import nn
from model import GPTConfig, make_model
def net():
    torch.manual_seed(0); return nn.Sequential(nn.Embedding(43, 32), nn.Linear(32, 32), nn.ReLU(), nn.Linear(32, 43)).to('cuda')
def two(name, lr, **k):                               # loss_a, update, then the slopes of loss_b alone
    m = net(); o = getattr(torch.optim, name)(m.parameters(), lr=lr, **k); X = torch.arange(8, device='cuda'); s = m(X); la, lb = F.cross_entropy(s, X), s.pow(2).mean()
    w = m[3].weight; v, before = w._version, w.detach().clone(); la.backward(retain_graph=True); o.step(); after = w._version; o.zero_grad(); lb.backward()
    return m[1].weight.grad, [v, after], (w - before).abs().max().item()
m = net(); m(torch.arange(8, device='cuda')).pow(2).mean().backward(); right = m[1].weight.grad
out = {'torch': torch.__version__, 'card': torch.cuda.get_device_name(0)}
for name, lr in (('SGD', .1), ('Adam', 1e-3), ('AdamW', 1e-3)):
    g, v, moved = two(name, lr, fused=True); out['fused ' + name] = {'counter': v, 'moved': moved, 'error in first Linear': (g - right).abs().max().item(), 'largest right slope there': right.abs().max().item()}
    try: two(name, lr); out['default ' + name] = 'no error'
    except RuntimeError as e: out['default ' + name] = str(e).split('. Hint')[0]
def record(dev):
    m = make_model(GPTConfig()).to(dev); block = [c for c in m.modules() if type(c).__name__ == 'Block'][0]; x = torch.randn(8, 64, 256, generator=torch.Generator().manual_seed(0)).to(dev).requires_grad_(); N, order = [], []
    def walk(n):
        if n is not None and n not in N: N.append(n); [walk(k) for k, _ in n.next_functions]
    loss = block(x).pow(2).mean(); walk(loss.grad_fn)
    for i, n in enumerate(N): n.register_prehook(lambda g, i=i: order.append(i))
    loss.backward(); return [n.name() for n in N], order, [[N.index(k) for k, _ in n.next_functions if k is not None] for n in N]
a, b = record('cpu'), record('cuda')
out['block'] = {'cpu nodes': len(a[0]), 'cuda nodes': len(b[0]), 'names differ': [[p, q] for p, q in zip(a[0], b[0]) if p != q], 'same edges': a[2] == b[2], 'same order': a[1] == b[1]}
json.dump(out, open(H + '/card.json', 'w'), indent=1); print(json.dumps(out, indent=1))
