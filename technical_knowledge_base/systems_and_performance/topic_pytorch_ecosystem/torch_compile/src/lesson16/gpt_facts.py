"""Called by on_cpu.py: what makes PyTorch read the small GPT again, how large its compiled graph is, dropout, how close the results are."""
import collections, json, torch
from model import GPTConfig, get_batch, make_model
torch.set_num_threads(4); graphs = []; R = {}; x, y = get_batch(GPTConfig(), 0)
def keep(g, i): graphs.append(g); return g
m = make_model(); f = torch.compile(m, backend=keep); f(x, y)
R['nodes'] = dict(collections.Counter(n.op for n in graphs[0].graph.nodes)); R['graphs'] = len(graphs)
def new(work): n = len(graphs); work(); return len(graphs) - n
opt = torch.optim.AdamW(f.parameters()); f(x, y)[1].backward(); opt.step(); R['new readings'] = {'after an update': new(lambda: f(x, y))}
f.eval(); R['new readings']['after eval()'] = new(lambda: f(x, y)); f.train()
with torch.no_grad(): R['new readings']['under no_grad'] = new(lambda: f(x, y))
R['new readings']['batch of 4'] = new(lambda: f(x[:4], y[:4])); R['new readings']['batch of 3'] = new(lambda: f(x[:3], y[:3]))
R['parameters of the wrapper'] = sum(p.numel() for p in f.parameters()); R['same tensors'] = all(a is b for a, b in zip(f.parameters(), m.parameters()))
a, b = make_model(), make_model(); c = torch.compile(b); p, q = a(x, y), c(x, y); p[1].backward(); q[1].backward()
R['largest difference, scores'] = (p[0] - q[0]).abs().max().item(); R['largest difference, slopes'] = max((s.grad - t.grad).abs().max().item() for s, t in zip(a.parameters(), b.parameters()))
d = torch.nn.Dropout(.5); one = torch.ones(8); torch.manual_seed(0); R['dropout'] = d(one).tolist(); torch.manual_seed(0); R['dropout, compiled'] = torch.compile(d)(one).tolist()
print(json.dumps(R))
