"""The gradient through time of the untrained networks (figure "The gradient shrinks ...") with the norm taken in 64-bit numbers.
train_memory.py squares 32-bit entries: about 86 steps back the plain RNN's entries (1e-23) are fine but their squares are 0, so it recorded 1e-30.
python -B grad_init64.py -> runs/grad_init64.json (a few seconds). Same start (seed 0) and same sequences; compared with the recorded curves."""
import json, os, torch
import train_memory as T
H = os.path.dirname(os.path.abspath(__file__)); old = {r['kind']: r['grad_init'] for r in json.load(open(H + '/runs/memory_results.json'))['runs'] if r['tmax'] == 50 and r['seed'] == 0 and r['lr'] == 0.01}
import math
def curve(net, L=100, n=256):
    x, key = T.batch(L, n, torch.Generator().manual_seed(99)); net = net.double(); x = x.double(); r = net.rnn; H8 = T.H; c = {'rnn': torch.nn.RNNCell, 'gru': torch.nn.GRUCell, 'lstm': torch.nn.LSTMCell}[net.kind](T.V, H8).double()
    with torch.no_grad(): c.weight_ih.copy_(r.weight_ih_l0); c.weight_hh.copy_(r.weight_hh_l0); c.bias_ih.copy_(r.bias_ih_l0); c.bias_hh.copy_(r.bias_hh_l0)
    h = torch.zeros(n, H8).double(); m = h.clone(); hs = []
    for t in range(L):
        if net.kind == 'lstm': h, m = c(x[:, t], (h, m))
        else: h = c(x[:, t], h)
        h.retain_grad(); hs.append(h)
    torch.nn.functional.cross_entropy(net.out(h), key).backward(); g = [q.grad.norm(dim=1).mean().item() for q in hs]; return [round(math.log10(v / g[-1]), 3) for v in g]
out = {}
for k in ('rnn', 'gru', 'lstm'):
    torch.manual_seed(0); out[k] = curve(T.Net(k)); d = [abs(a - b) for a, b in zip(out[k], old[k]) if b > -18]; print(k, 'largest difference from the recorded curve above 1e-18:', max(d), '| 50 back', out[k][-51], '| 86 back', out[k][-87], 'recorded', old[k][-87], '| 99 back', out[k][0], old[k][0])
json.dump(out, open(H + '/runs/grad_init64.json', 'w'))
