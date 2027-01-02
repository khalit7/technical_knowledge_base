"""modadd.py: the modular-addition transformer that groks (Nanda et al. 2023, "Progress measures for grokking via
mechanistic interpretability"), trained here. Input "a b =" (tokens a, b in 0..112, "=" is token 113); the answer
(a + b) mod 113 is read at the "=" position. One layer, d_model 128, 4 heads of 32, MLP 512 with ReLU, no LayerNorm,
no biases in attention, untied embed and unembed, init as Nanda's original code (normal / sqrt(fan)).
Training: 30% of the 12,769 pairs (3,830), full batch, AdamW lr 1e-3, weight decay 1.0, betas (0.9, 0.98), linear warmup
over 10 steps, 40,000 steps, loss in float64 (log-softmax). Data split: random permutation with seed 598 (as Nanda's
notebook), the same split for every model seed; `--seed` sets the weights only.
Hook names follow TransformerLens (hook_embed, blocks.0.attn.hook_pattern, blocks.0.mlp.hook_post, ...), so lessons
use run_with_cache / run_with_hooks from transformer_lens.hook_points.
Outputs under $IT_WORLD/modadd/seed<k>/: ckpt_<step>.pt every 100 steps, log.json (every 10 steps);
out/modadd_seed<k>.json in the repo (every 50 steps plus the summary).
Variants: --wd 0 (no weight decay; run name seed0_wd0), --frac 0.5 (half the pairs; seed0_frac50).
Usage: CUDA_VISIBLE_DEVICES=<card> python modadd.py <seed> [--steps 40000] [--wd 1.0] [--frac 0.3] [--resume]"""
import argparse, json, math, os, time
import torch, torch.nn as nn, torch.nn.functional as F
from transformer_lens.hook_points import HookPoint
from transformer_lens import HookedRootModule

P, D, H, DH, DM, CTX = 113, 128, 4, 32, 512, 3
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world")), "modadd")

class Attn(nn.Module):
    def __init__(s):
        super().__init__()
        s.W_Q, s.W_K, s.W_V = (nn.Parameter(torch.randn(H, D, DH) / math.sqrt(D)) for _ in range(3))
        s.W_O = nn.Parameter(torch.randn(H, DH, D) / math.sqrt(D))
        s.register_buffer("mask", torch.tril(torch.ones(CTX, CTX)).bool())
        s.hook_q, s.hook_k, s.hook_v, s.hook_attn_scores, s.hook_pattern, s.hook_z = (HookPoint() for _ in range(6))
    def forward(s, x):                                              # x [B, T, D]
        q = s.hook_q(torch.einsum("btd,hde->bthe", x, s.W_Q))
        k = s.hook_k(torch.einsum("btd,hde->bthe", x, s.W_K))
        v = s.hook_v(torch.einsum("btd,hde->bthe", x, s.W_V))
        sc = torch.einsum("bqhe,bkhe->bhqk", q, k) / math.sqrt(DH)
        T = x.shape[1]
        sc = s.hook_attn_scores(sc.masked_fill(~s.mask[:T, :T], float("-inf")))
        pat = s.hook_pattern(sc.softmax(-1))
        z = s.hook_z(torch.einsum("bhqk,bkhe->bqhe", pat, v))
        return torch.einsum("bqhe,hed->bqd", z, s.W_O)

class MLP(nn.Module):
    def __init__(s):
        super().__init__()
        s.W_in = nn.Parameter(torch.randn(D, DM) / math.sqrt(D)); s.b_in = nn.Parameter(torch.zeros(DM))
        s.W_out = nn.Parameter(torch.randn(DM, D) / math.sqrt(D)); s.b_out = nn.Parameter(torch.zeros(D))
        s.hook_pre, s.hook_post = HookPoint(), HookPoint()
    def forward(s, x):
        return s.hook_post(F.relu(s.hook_pre(x @ s.W_in + s.b_in))) @ s.W_out + s.b_out

class Block(nn.Module):
    def __init__(s):
        super().__init__()
        s.attn, s.mlp = Attn(), MLP()
        s.hook_resid_pre, s.hook_attn_out, s.hook_resid_mid, s.hook_mlp_out, s.hook_resid_post = (HookPoint() for _ in range(5))
    def forward(s, x):
        x = s.hook_resid_pre(x)
        x = s.hook_resid_mid(x + s.hook_attn_out(s.attn(x)))
        return s.hook_resid_post(x + s.hook_mlp_out(s.mlp(x)))

class ModAdd(HookedRootModule):
    def __init__(s):
        super().__init__()
        s.W_E = nn.Parameter(torch.randn(P + 1, D) / math.sqrt(D))
        s.W_pos = nn.Parameter(torch.randn(CTX, D) / math.sqrt(D))
        s.blocks = nn.ModuleList([Block()])
        s.W_U = nn.Parameter(torch.randn(D, P) / math.sqrt(P))
        s.hook_embed, s.hook_pos_embed = HookPoint(), HookPoint()
        s.setup()
    def forward(s, tokens):                                         # tokens [B, 3] -> logits [B, 3, P]
        x = s.hook_embed(s.W_E[tokens]) + s.hook_pos_embed(s.W_pos[: tokens.shape[1]])[None]
        for b in s.blocks: x = b(x)
        return x @ s.W_U

def data(device, frac=0.3):
    a, b = torch.meshgrid(torch.arange(P), torch.arange(P), indexing="ij")
    toks = torch.stack([a.reshape(-1), b.reshape(-1), torch.full((P * P,), P)], 1)
    lab = (toks[:, 0] + toks[:, 1]) % P
    perm = torch.randperm(P * P, generator=torch.Generator().manual_seed(598))
    n = int(frac * P * P)
    tr, te = perm[:n], perm[n:]
    return toks.to(device), lab.to(device), tr.to(device), te.to(device)

def loss_acc(model, toks, lab):
    lg = model(toks)[:, -1].to(torch.float64)
    return F.cross_entropy(lg, lab), (lg.argmax(-1) == lab).float().mean()

def load(seed, step, device="cpu", name=None):
    m = ModAdd(); m.load_state_dict(torch.load(os.path.join(ROOT, name or f"seed{seed}", f"ckpt_{step}.pt"), map_location=device)["model"])
    return m.to(device).eval()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("seed", type=int); ap.add_argument("--steps", type=int, default=40000)
    ap.add_argument("--resume", action="store_true"); ap.add_argument("--wd", type=float, default=1.0); ap.add_argument("--frac", type=float, default=0.3); ap.add_argument("--max-minutes", type=float, default=22)
    a = ap.parse_args()
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8"); torch.use_deterministic_algorithms(True)
    name = f"seed{a.seed}" + ("" if a.wd == 1.0 else f"_wd{a.wd:g}") + ("" if a.frac == 0.3 else f"_frac{round(a.frac * 100)}")
    dev = os.environ.get("DEV", "cuda"); d = os.path.join(ROOT, name); os.makedirs(d, exist_ok=True)
    torch.manual_seed(a.seed); model = ModAdd().to(dev)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=a.wd, betas=(0.9, 0.98))
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda st: min(st / 10, 1.0))
    toks, lab, tr, te = data(dev, a.frac); log, start = [], 0
    if a.resume:
        last = max((int(f[5:-3]) for f in os.listdir(d) if f.startswith("ckpt_")), default=None)
        if last:
            ck = torch.load(os.path.join(d, f"ckpt_{last}.pt"), map_location=dev)
            model.load_state_dict(ck["model"]); opt.load_state_dict(ck["opt"]); sched.load_state_dict(ck["sched"])
            torch.set_rng_state(ck["rng"]); start = last
            log = [r for r in json.load(open(os.path.join(d, "log.json")))["log"] if r[0] < start]
    t0 = time.time()
    for step in range(start, a.steps + 1):
        if step % 10 == 0:
            with torch.no_grad():
                ltr, atr = loss_acc(model, toks[tr], lab[tr]); lte, ate = loss_acc(model, toks[te], lab[te])
            log.append([step, round(ltr.item(), 7), round(lte.item(), 7), round(atr.item(), 5), round(ate.item(), 5)])
        if step % 100 == 0:
            torch.save(dict(model=model.state_dict(), opt=opt.state_dict(), sched=sched.state_dict(), rng=torch.get_rng_state(), step=step),
                       os.path.join(d, f"ckpt_{step}.pt"))
            json.dump(dict(cols=["step", "train_loss", "test_loss", "train_acc", "test_acc"], log=log), open(os.path.join(d, "log.json"), "w"))
            if step % 2000 == 0: print(step, log[-1], f"{time.time() - t0:.0f}s", flush=True)
            if time.time() - t0 > a.max_minutes * 60 and step < a.steps:
                print("stopping for the lock; resume with --resume", flush=True); return
        if step == a.steps: break
        l, _ = loss_acc(model, toks[tr], lab[tr])
        opt.zero_grad(set_to_none=True); l.backward(); opt.step(); sched.step()
    first = lambda col, thr, below=False: next((r[0] for r in log if (r[col] < thr if below else r[col] >= thr)), None)
    summ = dict(name=name, seed=a.seed, weight_decay=a.wd, train_frac=a.frac, data_seed=598, steps=a.steps, n_train=int(tr.numel()), n_test=int(te.numel()),
                train_acc_1=first(3, 1.0), train_loss_below_1em3=first(1, 1e-3, True),
                test_acc_0_5=first(4, 0.5), test_acc_0_99=first(4, 0.99), test_acc_1=first(4, 1.0),
                test_loss_below_1em2=first(2, 1e-2, True), final=log[-1], seconds_last_chunk=round(time.time() - t0))
    json.dump(dict(summary=summ, cols=["step", "train_loss", "test_loss", "train_acc", "test_acc"],
                   log=[r for r in log if r[0] % 50 == 0]), open(os.path.join(HERE, "out", f"modadd_{name}.json"), "w"), separators=(",", ":"))
    print("summary", summ, flush=True)

if __name__ == "__main__":
    main()
