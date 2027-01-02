"""toy_linear.py (lesson 3): the 20-into-5 toy WITHOUT the ReLU at every sparsity of the world's intro sweep.
The world trained the linear model only at S = 0 (intro_linear); this fills the other sparsities with the world's recipe
(src/world/toy_superposition.py: same init seeds 1000+s, AdamW lr 1e-3, no weight decay, batch 4096, 20,000 steps,
evaluation on 10 fixed batches of 4096, generator seed 999), on CPU.
Training draws each value once (present if u < p, value u / p: the same distribution as the world's two draws, half the
random numbers, because CPU random generation was the bottleneck); the evaluation set uses the world's two draws. Output: out/toy_linear.json (and the weights,
~/kb_data/interp/l3/toy_linear.pt). Usage: nice -n 15 $IT_WORLD/venv/bin/python toy_linear.py"""
import json, os, time, torch
torch.set_num_threads(8)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
BIG = os.path.expanduser("~/kb_data/interp/l3")
SEEDS = [0, 1, 2, 3, 4]; STEPS, BATCH, LR = 20_000, 4096, 1e-3
n, m = 20, 5
Ss = [0.0, 0.7, 0.9, 0.97, 0.99, 0.997, 0.999]
imp = (0.7 ** torch.arange(n).float())[None].repeat(len(Ss), 1)
p = 1 - torch.tensor(Ss)
K, S = len(Ss), len(SEEDS)
Ws = []
for s in SEEDS:
    g = torch.Generator().manual_seed(1000 + s)
    Ws.append(torch.nn.init.xavier_normal_(torch.empty(K, m, n), generator=g))
W = torch.stack(Ws, 1).requires_grad_(); b = torch.zeros(K, S, n).requires_grad_()
opt = torch.optim.AdamW([W, b], lr=LR, weight_decay=0.0)
imp_ = imp[:, None, None, :]; p_ = p[:, None, None, None]
g = torch.Generator().manual_seed(12345); t0 = time.time()
for step in range(STEPS):
    u = torch.rand(K, S, BATCH, n, generator=g)
    x = torch.where(u < p_, u / p_, torch.zeros(()))            # present with chance p, then uniform on [0, 1]: one draw instead of two
    y = torch.einsum("ksmn,ksbm->ksbn", W, torch.einsum("ksmn,ksbn->ksbm", W, x)) + b[:, :, None, :]
    loss = (imp_ * (y - x) ** 2).mean(2).sum(-1)
    opt.zero_grad(set_to_none=True); loss.sum().backward(); opt.step()
    if step % 1000 == 0: print(step, round(time.time() - t0), flush=True)
with torch.no_grad():
    ge = torch.Generator().manual_seed(999); tot = 0
    for _ in range(10):
        x = torch.rand(K, S, BATCH, n, generator=ge)
        x = x * (torch.rand(K, S, BATCH, n, generator=ge) < p_)
        y = torch.einsum("ksmn,ksbm->ksbn", W, torch.einsum("ksmn,ksbn->ksbm", W, x)) + b[:, :, None, :]
        tot = tot + (imp_ * (y - x) ** 2).mean(2).sum(-1)
    L = tot / 10
    norms = W.norm(dim=-2)
kept = (norms > 0.5).sum(-1)
assert torch.isfinite(L).all()
os.makedirs(BIG, exist_ok=True)
torch.save(dict(W=W.detach(), b=b.detach(), loss=L), os.path.join(BIG, "toy_linear.pt"))
json.dump(dict(S=Ss, seeds=SEEDS, steps=STEPS, batch=BATCH, lr=LR, device="cpu", seconds=round(time.time() - t0),
               loss=[[round(float(v), 6) for v in r] for r in L], kept=kept.tolist(),
               norms=[[[round(float(v), 4) for v in nn_] for nn_ in r] for r in norms]),
          open(os.path.join(OUT, "toy_linear.json"), "w"))
print("done", round(time.time() - t0), "s; kept", kept.tolist())
