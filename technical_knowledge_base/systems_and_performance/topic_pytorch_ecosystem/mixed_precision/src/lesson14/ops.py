"""Which dtype do single operations give under autocast? Called by on_card.py (cuda) and on_cpu.py (cpu)."""
import torch, torch.nn.functional as F
def table(dev):
    out = {}; r = lambda *s: torch.rand(*s, device=dev); a, w = r(4, 8), r(8, 8); half = (a.to(torch.bfloat16)); one = torch.ones(8, device=dev); t = torch.zeros(4, dtype=torch.long, device=dev); q = r(1, 2, 4, 8)
    calls = {'matmul': lambda x: x @ w, 'F.linear': lambda x: F.linear(x, w), 'scaled_dot_product_attention': lambda x: F.scaled_dot_product_attention(*[q.to(x.dtype)] * 3), 'conv1d': lambda x: F.conv1d(x[None], r(4, 4, 3)),
             'softmax': lambda x: x.softmax(-1), 'log_softmax': lambda x: x.log_softmax(-1), 'layer_norm': lambda x: F.layer_norm(x, (8,)), 'rms_norm': lambda x: F.rms_norm(x, (8,)), 'cross_entropy': lambda x: F.cross_entropy(x, t), 'mse_loss': lambda x: F.mse_loss(x, x * 0), 'x ** 2': lambda x: x ** 2, 'exp': lambda x: x.exp(), 'log': lambda x: x.log(), 'sum': lambda x: x.sum(), 'cumsum': lambda x: x.cumsum(-1), 'norm': lambda x: x.norm(),
             'mean': lambda x: x.mean(), 'gelu': lambda x: F.gelu(x), 'relu': lambda x: F.relu(x), 'x * x': lambda x: x * x, 'sqrt': lambda x: x.sqrt(), 'sigmoid': lambda x: x.sigmoid(), 'x + float32': lambda x: x + one, 'embedding': lambda x: F.embedding(t, w)}
    for k, f in calls.items():
        with torch.autocast(dev, dtype=torch.bfloat16):
            v = []
            for x in (half, a):
                try: v.append(str(f(x).dtype)[6:])
                except Exception as ex: v.append(type(ex).__name__ + ': ' + str(ex)[:90])
        out[k] = {'given bfloat16': v[0], 'given float32': v[1]}
    return out
