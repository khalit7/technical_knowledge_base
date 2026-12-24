"""One training step on a real batch of four, seen whole; and what cutting a batch into parts does to its gradient. CPU, float32, 2 minutes. Writes step.json."""
import json, time, numpy as np, torch, torch.nn.functional as F
from data import W, H, split
from loop import embed, loss_of
torch.set_num_threads(4); s, clean, train, held, why = split(); C = json.load(open(f'{H}/choose.json'))['chosen']; r = lambda x, d=4: round(float(x), d); R = lambda t, d=4: [[r(x, d) for x in y] for y in t]
B = {'kidney': '1148', 'drugs': '764', 'alcohol': '1268', 'desmond': '1156'}; assert set(B.values()) <= set(train); D = [list(s.rel[q]) for q in B.values()]; assert all(len(d) == 1 for d in D); D = [d[0] for d in D]
m = W.encoder('minilm'); m.eval(); cl, ps = [s.claims[q] for q in B.values()], [s.texts[d] for d in D]; none = torch.zeros(4, 4, dtype=torch.bool); o = {'settings': C, 'batch': {n: {'claim': q, 'text': s.claims[q], 'label': s.label(q), 'abstract': d, 'title': s.docs[d]['title'], 'start': s.docs[d]['text'][:400], 'tokens, claim and abstract, abstract uncut': [len(m.tokenizer(s.claims[q])['input_ids']), len(m.tokenizer(s.texts[d], truncation=True, max_length=256)['input_ids']), len(m.tokenizer(s.texts[d])['input_ids'])]} for (n, q), d in zip(B.items(), D)}}
def table(): return embed(m, cl) @ embed(m, ps).T
def rank():
    X = W.encode(m, s.texts.values()); Q = W.encode(m, cl); at = {d: i for i, d in enumerate(s.texts)}; return [int(1 + (X @ q > X[at[d]] @ q).sum()) for q, d in zip(Q, D)]
kept = []; hooks = torch.autograd.graph.saved_tensors_hooks(lambda t: (kept.append((t.data_ptr(), t.numel() * t.element_size())), t)[1], lambda t: t)
with hooks: A = table(); A.retain_grad(); row = F.cross_entropy(A / .05, torch.arange(4), reduction='none'); L = loss_of(A, none)
par = {p.data_ptr() for p in m.parameters()}; o['kept for the way back, MB, without the weights'] = r(sum(v for k, v in dict(kept).items() if k not in par) / 1e6, 1)
o['before'] = {'table': R(A.detach()), 'after division by 0.05': R(A.detach() / .05, 2), 'shares': R(F.softmax(A.detach() / .05, 1)), 'loss of each row': [r(x) for x in row], 'loss': r(L), 'rank of the marked abstract in the library': rank()}
o['temperature 1'] = {'shares': R(F.softmax(A.detach(), 1)), 'loss of each row': [r(x) for x in F.cross_entropy(A.detach(), torch.arange(4), reduction='none')]}
z = A.detach()[3]; f = lambda v, t=.05: r(F.cross_entropy(v[None] / t, torch.tensor([3])), 4); n = lambda j, e: torch.tensor([x + (e if i == j else 0) for i, x in enumerate(z.tolist())])
o['row desmond, one score moved by +0.01'] = {name: f(n(j, .01)) for j, name in enumerate(B)}; o['row desmond, one score moved by +0.01']['none'] = f(z)
L.backward(); o['before']['gradient of each row loss with respect to each score'] = R(A.grad * 4, 3); opt = torch.optim.AdamW(m.parameters(), lr=C['lr']); old = [p.detach().clone() for p in m.parameters()]; opt.step(); P = sum(p.numel() for p in m.parameters())
o['weights'] = {'numbers': P, 'MB': r(P * 4 / 1e6, 1), 'moved, mean of the absolute change': float(f'{sum((a - b).abs().sum().item() for a, b in zip(m.parameters(), old)) / P:.3g}'), 'mean of their absolute size': float(f'{sum(b.abs().sum().item() for b in old) / P:.3g}'), 'numbers that got a gradient': sum(int((p.grad != 0).sum()) for p in m.parameters() if p.grad is not None)}
with torch.no_grad(): A = table()
o['after'] = {'table': R(A), 'shares': R(F.softmax(A / .05, 1)), 'loss of each row': [r(x) for x in F.cross_entropy(A / .05, torch.arange(4), reduction='none')], 'loss': r(loss_of(A, none)), 'rank of the marked abstract in the library': rank()}
# --- a batch of 32 in parts: the gradient of the whole, of 4 parts of 8 (accumulation), and with GradCache
m = W.encoder('minilm'); m.eval(); ids = train[:]; import random; random.Random(0).shuffle(ids); pick, used = [], set()
for q in ids:
    if len(pick) < 32 and not set(s.rel[q]) & used: pick.append(q); used |= set(s.rel[q])
c, p = [s.claims[q] for q in pick], [s.texts[list(s.rel[q])[0]] for q in pick]; no = lambda k: torch.zeros(k, k, dtype=torch.bool); g = lambda: torch.cat([x.grad.flatten() for x in m.parameters() if x.grad is not None]).clone(); par = {x.data_ptr() for x in m.parameters()}
def seen(f):
    big = [0]; now = {}
    def pack(t):
        if t.data_ptr() not in par: now[t.data_ptr()] = t.numel() * t.element_size()
        return t
    m.zero_grad(); 
    with torch.autograd.graph.saved_tensors_hooks(pack, lambda t: t): v = f(lambda: (big.__setitem__(0, max(big[0], sum(now.values()))), now.clear()))
    return g(), v, r(big[0] / 1e6, 0)
def whole(done): l = loss_of(embed(m, c) @ embed(m, p).T, no(32)); done(); l.backward(); return l.item()
def parts(done):
    t = 0
    for i in range(0, 32, 8): l = loss_of(embed(m, c[i:i + 8]) @ embed(m, p[i:i + 8]).T, no(8)) / 4; done(); l.backward(); t += l.item()
    return t
def cached(done):
    with torch.no_grad(): Q, X = (torch.cat([embed(m, v[i:i + 8]) for i in range(0, 32, 8)]) for v in (c, p))
    Q.requires_grad_(); X.requires_grad_(); l = loss_of(Q @ X.T, no(32)); l.backward()                      # the gradient at the 64 vectors
    for v, G in ((c, Q.grad), (p, X.grad)):
        for i in range(0, 32, 8): y = embed(m, v[i:i + 8]); done(); y.backward(G[i:i + 8])                    # each part again, now with its way back
    return l.item()
a, la, ma = seen(whole); b, lb, mb = seen(parts); d, ld, md = seen(cached); rel = lambda x: float(f'{(x - a).norm() / a.norm():.2g}')
o['32 in parts of 8'] = {'loss': {'whole': r(la), 'accumulated': r(lb), 'GradCache': r(ld)}, 'gradient, distance from the whole, relative': {'accumulated': rel(b), 'GradCache': rel(d)}, 'cosine with the whole': {'accumulated': r(F.cosine_similarity(a, b, 0), 3)}, 'largest kept for a way back, MB': {'whole': ma, 'accumulated': mb, 'GradCache': md}, 'claims with a clash': 0}
json.dump(o, open(f'{H}/step.json', 'w'), indent=1); print(json.dumps(o, indent=None)[:6000])
