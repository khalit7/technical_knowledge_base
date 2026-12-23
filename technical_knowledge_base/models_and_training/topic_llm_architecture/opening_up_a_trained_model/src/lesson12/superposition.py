"""superposition.py: the toy of Elhage et al. 2022 (Toy Models of Superposition), and a sparse autoencoder on its 2 numbers.
Toy: 5 features, each 0 with probability S, else uniform on [0, 1]; squeezed into 2 numbers h = W x; read back as ReLU(W^T h + b);
loss: squared error, every feature equally important. Trained at S = 0, 0.7, 0.9, 0.97, seeds 0, 1, 2 (AdamW lr 0.01, 6,000 steps of 1,024).
SAE: on h of the trained S = 0.9 toys (seeds 0, 1, 2, 0, 1) and of 5 UNTRAINED toys (random W), 5 latents, top-1: z keeps only the largest of
ReLU(W_e h + b_e), h' = W_d z, unit-length decoder columns started from data points; squared error; SAE seeds 0 to 4. Match: for each true direction (a column of W),
the best cosine with any decoder column. CPU, 4 threads.  python superposition.py  ->  out/superposition.json"""
import json, math, os, torch
H = os.path.dirname(os.path.abspath(__file__)); torch.set_num_threads(4)
N, M_, STEPS, B = 5, 2, 6000, 1024


def batch(S, g, n=B):
    x = torch.rand(n, N, generator=g); return x * (torch.rand(n, N, generator=g) > S)


def train_toy(S, seed):
    g = torch.Generator().manual_seed(seed); torch.manual_seed(seed)
    W = torch.nn.Parameter(torch.randn(M_, N) * 0.5); b = torch.nn.Parameter(torch.zeros(N))
    opt = torch.optim.AdamW([W, b], lr=0.01, weight_decay=0.0)
    for s in range(STEPS):
        x = batch(S, g); y = torch.relu(x @ W.T @ W + b); loss = ((y - x) ** 2).sum(-1).mean()
        opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        x = batch(S, torch.Generator().manual_seed(999), 20000); loss = float(((torch.relu(x @ W.T @ W + b) - x) ** 2).sum(-1).mean())
    return W.detach(), b.detach(), loss


def angles(W):
    n = W.norm(dim=0); return [round(math.degrees(math.atan2(float(W[1, i]), float(W[0, i]))) % 360, 1) for i in range(N)], [round(float(v), 3) for v in n]


def train_sae(W, S, seed, k=5, steps=6000):
    """a sparse autoencoder that keeps only its largest latent (top-1): z = the largest of ReLU(W_e h + b_e), the rest set to 0; h' = W_d z.
    Decoder columns kept at length 1; started from 5 data points (a common start). Squared error only."""
    g = torch.Generator().manual_seed(100 + seed); torch.manual_seed(100 + seed)
    hh = batch(S, g, 4096) @ W.T; hh = hh[hh.norm(dim=1) > 0.3]; d = hh[torch.randperm(len(hh), generator=g)[:k]].T.clone(); d /= d.norm(dim=0, keepdim=True)
    Wd = torch.nn.Parameter(d.clone()); We = torch.nn.Parameter(d.T.clone()); be = torch.nn.Parameter(torch.zeros(k))
    opt = torch.optim.Adam([We, be, Wd], lr=0.01)
    def enc(h):
        a = torch.relu(h @ We.T + be); v, i = a.topk(1, -1); return torch.zeros_like(a).scatter(-1, i, v)
    for s in range(steps):
        h = batch(S, g) @ W.T
        with torch.no_grad(): Wd /= Wd.norm(dim=0, keepdim=True)
        loss = ((enc(h) @ Wd.T - h) ** 2).sum(-1).mean(); opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        Wd /= Wd.norm(dim=0, keepdim=True); h = batch(S, torch.Generator().manual_seed(999), 20000) @ W.T; z = enc(h)
        fvu = float(((z @ Wd.T - h) ** 2).sum(-1).mean() / ((h - h.mean(0)) ** 2).sum(-1).mean())
        U = W / W.norm(dim=0, keepdim=True); best = (U.T @ Wd).max(1).values
        return dict(match=[round(float(v), 4) for v in best], min_match=round(float(best.min()), 4), frac_var_unexplained=round(fvu, 4),
                    We=[[round(float(v), 4) for v in r] for r in We.detach()], be=[round(float(v), 4) for v in be.detach()], Wd=[[round(float(v), 4) for v in r] for r in Wd.detach().T])


out = dict(n=N, m=M_, steps=STEPS, batch=B, toy={}, sae={})
for S in (0.0, 0.7, 0.9, 0.97):
    rows = []
    for seed in (0, 1, 2):
        W, b, loss = train_toy(S, seed); ang, nrm = angles(W)
        rows.append(dict(seed=seed, loss=round(loss, 5), angles=ang, norms=nrm, bias=[round(float(v), 4) for v in b], W=[[round(float(v), 4) for v in r] for r in W],
                         represented=sum(v > 0.5 for v in nrm)))
        print("S", S, "seed", seed, "represented", rows[-1]["represented"], "norms", nrm, "angles", ang, "bias", rows[-1]["bias"], "loss", round(loss, 4), flush=True)
    out["toy"][str(S)] = rows
# the SAE: on the trained S = 0.9 toy (seed 0), and on an untrained toy (random W, seeds 0..2)
SEEDS = range(5)
for name, Ws in (("trained", [torch.tensor(out["toy"]["0.9"][s % 3]["W"]) for s in SEEDS]), ("untrained", [torch.randn(M_, N, generator=torch.Generator().manual_seed(500 + s)) * 0.5 for s in SEEDS])):
    out["sae"][name] = []
    for seed in SEEDS:
        r = train_sae(Ws[seed], 0.9, seed); r["W_true"] = [[round(float(v), 4) for v in row] for row in Ws[seed]]
        if name == "untrained":   # what the untrained toy does with its input: its reconstruction loss (bias 0)
            x = batch(0.9, torch.Generator().manual_seed(999), 20000); r["toy_loss"] = round(float(((torch.relu(x @ Ws[seed].T @ Ws[seed]) - x) ** 2).sum(-1).mean()), 5)
        out["sae"][name].append(r); print("SAE", name, seed, "match", r["match"], "fvu", r["frac_var_unexplained"], r.get("toy_loss"), flush=True)
x = batch(0.9, torch.Generator().manual_seed(999), 20000); out["zero_loss"] = round(float((x ** 2).sum(-1).mean()), 5)   # loss of outputting all zeros
os.makedirs(os.path.join(H, "out"), exist_ok=True); json.dump(out, open(os.path.join(H, "out/superposition.json"), "w"), indent=1)
