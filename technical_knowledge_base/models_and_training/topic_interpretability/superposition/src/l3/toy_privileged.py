"""toy_privileged.py (lesson 3): Elhage et al.'s "ReLU hidden layer" toy, where the hidden numbers are neurons.
  h = ReLU(W x), x' = ReLU(W^T h + b); n = 10 features, m = 5 neurons, importance 0.75^i (their setting), features present
  with chance 1 - S, then uniform on [0, 1] (one draw: present if u < 1 - S, value u / (1 - S)).
Elhage et al. trained 1,000 models per sparsity and drew the lowest-loss one; we train 40 seeds per sparsity and keep
every seed's count, marking the lowest-loss one. AdamW lr 1e-3, batch 1024, 10,000 steps, CPU, 8 threads.
Known answer: here we know the features, so a neuron's features are read straight from W: feature i counts for neuron k
when |W[k, i]| > 0.5 * max |W| of that neuron and the feature's own arrow (column) is longer than 0.5.
Output out/toy_privileged.json; weights ~/kb_data/interp/l3/toy_privileged.pt."""
import json, os, time, torch
torch.set_num_threads(8)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
n, m, SEEDS, STEPS, BATCH, LR = 10, 5, 40, 10_000, 1024, 1e-3
Ss = [0.0, 0.7, 0.9, 0.97, 0.99, 0.997]
K = len(Ss); imp = (0.75 ** torch.arange(n).float()); pr = (1 - torch.tensor(Ss))[:, None, None, None]
Ws = [torch.nn.init.xavier_normal_(torch.empty(K, m, n), generator=torch.Generator().manual_seed(2000 + s)) for s in range(SEEDS)]
W = torch.stack(Ws, 1).requires_grad_(); b = torch.zeros(K, SEEDS, n).requires_grad_()
opt = torch.optim.AdamW([W, b], lr=LR, weight_decay=0.0); g = torch.Generator().manual_seed(777); t0 = time.time()
def fwd(x): return torch.relu(torch.einsum("ksmn,ksbm->ksbn", W, torch.relu(torch.einsum("ksmn,ksbn->ksbm", W, x))) + b[:, :, None, :])
for step in range(STEPS):
    u = torch.rand(K, SEEDS, BATCH, n, generator=g); x = torch.where(u < pr, u / pr, torch.zeros(()))
    loss = (imp * (fwd(x) - x) ** 2).mean(2).sum(-1)
    opt.zero_grad(set_to_none=True); loss.sum().backward(); opt.step()
    if step % 2000 == 0: print(step, round(time.time() - t0), flush=True)
with torch.no_grad():
    ge = torch.Generator().manual_seed(999); tot = 0
    for _ in range(10):
        u = torch.rand(K, SEEDS, 4096, n, generator=ge); x = torch.where(u < pr, u / pr, torch.zeros(()))
        tot = tot + (imp * (fwd(x) - x) ** 2).mean(2).sum(-1)
    L = tot / 10; Wd = W.detach()
assert torch.isfinite(L).all()
col = Wd.norm(dim=2)                                        # [K, S, n]: each feature's arrow length
kept = col > 0.5
mx = Wd.abs().max(-1, keepdim=True).values                  # per neuron
feat = (Wd.abs() > 0.5 * mx) & kept[:, :, None, :] & (mx > 0.1)   # [K, S, m, n]
per_neuron = feat.sum(-1)                                   # features per neuron
res = dict(S=Ss, n=n, m=m, importance="0.75^i", seeds=SEEDS, steps=STEPS, batch=BATCH, lr=LR, seconds=round(time.time() - t0),
           loss=[[round(float(v), 6) for v in r] for r in L], best_seed=L.argmin(1).tolist(), kept=kept.sum(-1).tolist(),
           per_neuron=per_neuron.tolist(),
           hist=[[int((per_neuron[k] == j).sum()) for j in range(6)] for k in range(K)],       # over all seeds' neurons
           best_hist=[[int((per_neuron[k, int(L[k].argmin())] == j).sum()) for j in range(6)] for k in range(K)],
           best_W=[[[round(float(v), 3) for v in r] for r in Wd[k, int(L[k].argmin())]] for k in range(K)])
os.makedirs(os.path.expanduser("~/kb_data/interp/l3"), exist_ok=True)
torch.save(dict(W=Wd, b=b.detach(), loss=L), os.path.expanduser("~/kb_data/interp/l3/toy_privileged.pt"))
json.dump(res, open(os.path.join(OUT, "toy_privileged.json"), "w"), separators=(",", ":"))
print("done", res["seconds"], "s; kept (best)", [res["kept"][k][res["best_seed"][k]] for k in range(K)], "hist", res["hist"])
