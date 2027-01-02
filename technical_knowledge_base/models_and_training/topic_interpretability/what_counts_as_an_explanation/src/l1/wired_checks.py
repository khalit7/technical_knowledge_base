"""wired_checks.py: lesson 1's methods run on the wired model, whose mechanism we wrote by hand.

The wired model (src/world/wired.py, read only): 2 blocks, 2 heads each, attention only. Heads: 0.0 previous-token,
0.1 decoy (attends to itself, writes a copy nobody reads), 1.0 induction, 1.1 backup induction at half strength.
Task: BOS, 12 random tokens, the same 12 again; on the repeated half the right next token is the one that followed
the current token last time.

For each of the lesson's three kinds of claim, run the method and compare with the mechanism we know:
  1. behaviour: accuracy on the repeated half; on sequences with longer or shorter halves (off the distribution it was
     written for) and on first-half positions (where there is nothing to copy: the rule predicts chance).
  2. representation: a linear probe (logistic regression, numpy) for "the current token" read from the decoy block of the
     stream after block 0 (present, never used), and for "the previous token"; trained against a randomly initialised
     model of the same shape (the untrained control). (A label control that relabels token values one to one tests nothing
     and was removed after review.)
  3. mechanism: ablate each head and each pair of heads (zero and mean ablation), accuracy and logit difference.
  Traps: attention weight of each head against its ablation effect; input-gradient saliency, wired against randomised.
Writes out/wired_checks.json. CPU, a few seconds. Usage: python wired_checks.py (world venv)."""
import json, os, sys, math
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[_v] = "4"   # machine rule: at most 8 threads
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "..", "src", "world"))
import wired as W
torch.manual_seed(0); torch.set_num_threads(4)
OUT = os.path.join(H, "out"); os.makedirs(OUT, exist_ok=True)

def r(x, n=4): return float(f"{x:.{n}g}") if isinstance(x, float) else x

def batch_len(n, half, seed):
    g = torch.Generator().manual_seed(seed)
    h = torch.stack([torch.randperm(W.NV - 1, generator=g)[:half] + 1 for _ in range(n)])
    return torch.cat([torch.zeros(n, 1, dtype=torch.long), h, h], 1)

def logits(model, toks, hooks=()):
    with torch.no_grad(): return model.run_with_hooks(toks, fwd_hooks=list(hooks))

def score_half(lg, toks, half):
    """accuracy and logit difference on the repeated half (predict token i+1 at repeated token i)."""
    lg, tgt = lg[:, half + 1:-1], toks[:, half + 2:]
    right = lg.gather(-1, tgt[..., None])[..., 0]
    other = (lg[..., 1:].sum(-1) - right) / (W.NV - 2)
    rest = lg[..., 1:].scatter(-1, (tgt - 1)[..., None], float("-inf")).max(-1).values
    return dict(acc=(right > rest).float().mean().item(), logit_diff=(right - other).mean().item())


res = {}
model = W.Wired().eval()
toks = W.batch(2000, seed=1)                          # a fresh set (wired.py's own table uses seed 0)

# 1. behaviour ----------------------------------------------------------------
beh = {}
beh["repeated_half"] = score_half(logits(model, toks), toks, W.HALF)
# first half: nothing to copy; the "rule" (copy what followed last time) has no last time. Accuracy of predicting the true next token.
lg = logits(model, toks)
first_lg, first_tgt = lg[:, 1:W.HALF], toks[:, 2:W.HALF + 1]
rest = first_lg[..., 1:].scatter(-1, (first_tgt - 1)[..., None], float("-inf")).max(-1).values
beh["first_half_acc"] = (first_lg.gather(-1, first_tgt[..., None])[..., 0] > rest).float().mean().item()
# shorter halves (6 and 9 tokens, fewer positions than the model was written for): the rule holds off the written distribution?
for half in (4, 8):
    t = batch_len(2000, half, seed=2)
    beh[f"half_{half}"] = score_half(logits(model, t), t, half)
# a sequence whose second copy is shuffled: the rule says copy what followed last time, which is now not the next token
t = toks.clone(); g = torch.Generator().manual_seed(3)
for i in range(t.shape[0]): t[i, W.HALF + 1:] = t[i, W.HALF + 1:][torch.randperm(W.HALF, generator=g)]
beh["shuffled_second_copy_acc"] = score_half(logits(model, t), t, W.HALF)["acc"]
# does the model follow the rule there? top token = the token that followed the current token in the first copy
lg = logits(model, t)[:, W.HALF + 1:-1]
first = t[:, 1:W.HALF + 1]                                              # first copy, positions 1..HALF
agree = []
for i in range(t.shape[0]):
    nxt = {int(first[i, j]): int(first[i, j + 1]) for j in range(W.HALF - 1)}
    for q in range(lg.shape[1]):
        cur_tok = int(t[i, W.HALF + 1 + q])
        if cur_tok in nxt: agree.append(int(lg[i, q, 1:].argmax()) + 1 == nxt[cur_tok])
beh["shuffled_second_copy_follows_rule"] = sum(agree) / len(agree)
res["behaviour"] = {k: ({kk: r(vv) for kk, vv in v.items()} if isinstance(v, dict) else r(v)) for k, v in beh.items()}

# randomised control model: same shapes, Gaussian weights (the untrained control; Adebayo's parameter randomisation)
def randomised(seed):
    m = W.Wired().eval(); g = torch.Generator().manual_seed(100 + seed)
    with torch.no_grad():
        for name, p in m.named_parameters():
            p.copy_(torch.randn(p.shape, generator=g) / math.sqrt(p.shape[-2] if p.dim() >= 2 else 1))
    return m
rands = [randomised(s) for s in range(3)]
res["behaviour"]["randomised_acc"] = [r(score_half(logits(m, toks), toks, W.HALF)["acc"]) for m in rands]

# 2. representation: linear probes ---------------------------------------------
def cache(m, t, name):
    with torch.no_grad(): _, c = m.run_with_cache(t, names_filter=lambda n: n == name)
    return c[name]

def probe(X, y, ncls, Xte, yte, steps=300, lr=0.5, wd=1e-3):
    """multinomial logistic regression by full-batch gradient descent (numpy); returns train and test accuracy."""
    mu, sd = X.mean(0), X.std(0) + 1e-6; X = (X - mu) / sd; Xte = (Xte - mu) / sd
    Wt = np.zeros((X.shape[1], ncls)); b = np.zeros(ncls); Y = np.eye(ncls)[y]
    for _ in range(steps):
        z = X @ Wt + b; z -= z.max(1, keepdims=True); p = np.exp(z); p /= p.sum(1, keepdims=True)
        gW = X.T @ (p - Y) / len(X) + wd * Wt; gb = (p - Y).mean(0)
        Wt -= lr * gW; b -= lr * gb
    acc = lambda A, t: float(((A @ Wt + b).argmax(1) == t).mean())
    return acc(X, y), acc(Xte, yte)

def probe_sets(m, sl, label_fn, pos=None):
    """stream after block 0 at positions 1..24 (or only the positions in pos), the band sl; labels from label_fn."""
    ttr, tte = W.batch(600, seed=11), W.batch(600, seed=12)
    out = []
    for t in (ttr, tte):
        x = cache(m, t, "blocks.0.hook_resid_post")[:, 1:, :][:, :, sl]; y = label_fn(t)
        if pos is not None: x, y = x[:, [p - 1 for p in pos]], y[:, [p - 1 for p in pos]]
        out += [x.reshape(-1, x.shape[-1]).numpy(), y.reshape(-1).numpy()]
    return out

cur = lambda t: t[:, 1:]                                   # the token at each position
prev = lambda t: t[:, :-1]                                 # the token one position back
pr = {}
for nm, sl, fn in (("decoy_current", slice(W.DECOY, W.DECOY + W.NV), cur),
                   ("previous_block_previous", slice(W.PREV, W.PREV + W.NV), prev),
                   ("whole_stream_current", slice(0, W.D), cur)):
    Xtr, ytr, Xte, yte = probe_sets(model, sl, fn)
    tr, te = probe(Xtr, ytr, W.NV, Xte, yte)
    rnd = []
    for m in rands:
        Xtr, ytr, Xte, yte = probe_sets(m, sl, fn); rnd.append(r(probe(Xtr, ytr, W.NV, Xte, yte)[1]))
    pr[nm] = dict(train=r(tr), test=r(te), randomised_model_test=rnd)
pr["chance"] = r(1 / 20)
# why the randomised models' previous-token band reads above chance: accuracy by position (few earlier tokens against many)
for nm, ps_ in (("early_positions_2_to_6", list(range(2, 7))), ("late_positions_19_to_24", list(range(19, 25)))):
    rr = []
    for m in rands:
        Xtr, ytr, Xte, yte = probe_sets(m, slice(W.PREV, W.PREV + W.NV), prev, pos=ps_); rr.append(r(probe(Xtr, ytr, W.NV, Xte, yte)[1]))
    pr["previous_block_previous"]["randomised_" + nm] = rr
# the decoy copy is readable; is it used? remove it (zero the decoy block of the stream after block 0) and score
def zero_decoy(x, hook): x[:, :, W.DECOY:W.DECOY + W.NV] = 0; return x
pr["decoy_block_zeroed"] = {k: r(v) for k, v in score_half(logits(model, toks, [("blocks.0.hook_resid_post", zero_decoy)]), toks, W.HALF).items()}
def zero_prev(x, hook): x[:, :, W.PREV:W.PREV + W.NV] = 0; return x
pr["previous_block_zeroed"] = {k: r(v) for k, v in score_half(logits(model, toks, [("blocks.0.hook_resid_post", zero_prev)]), toks, W.HALF).items()}
def zero_tok(x, hook): x[:, :, W.TOK:W.TOK + W.NV] = 0; return x
pr["token_block_zeroed"] = {k: r(v) for k, v in score_half(logits(model, toks, [("blocks.0.hook_resid_post", zero_tok)]), toks, W.HALF).items()}
res["probes"] = pr

# 3. mechanism: ablations -------------------------------------------------------
heads = [(0, 0), (0, 1), (1, 0), (1, 1)]
with torch.no_grad(): _, c = model.run_with_cache(toks)
zmean = {l: c[f"blocks.{l}.attn.hook_z"].mean(0, keepdim=True) for l in (0, 1)}      # mean over sequences, per position
def abl(hs, kind):
    hooks = []
    for l, h in hs:
        def f(z, hook, l=l, h=h):
            z[:, :, h] = 0 if kind == "zero" else zmean[l][:, :, h]; return z
        hooks.append((f"blocks.{l}.attn.hook_z", f))
    return score_half(logits(model, toks, hooks), toks, W.HALF)
base = score_half(logits(model, toks), toks, W.HALF)
ab = {"none": {k: r(v) for k, v in base.items()}}
for kind in ("zero", "mean"):
    for hs in [[h] for h in heads] + [[heads[i], heads[j]] for i in range(4) for j in range(i + 1, 4)]:
        key = kind + ":" + "+".join(f"{l}.{h}" for l, h in hs)
        s = abl(hs, kind); ab[key] = {k: r(v) for k, v in s.items()}
res["ablation"] = ab

# traps 1: attention weight against ablation effect ----------------------------
# for each head, on the repeated half: the largest attention weight of the query (how sharply it looks somewhere),
# and the weight on the answer's earlier position (the token after the current token's first occurrence).
att = {}
for l, h in heads:
    pat = c[f"blocks.{l}.attn.hook_pattern"][:, h]                     # [B, q, k]
    q = torch.arange(W.HALF + 1, 2 * W.HALF)                          # repeated tokens except the last
    src = q - W.HALF + 1                                               # the answer's earlier position
    maxw = pat[:, q].max(-1).values.mean().item()
    on_ans = pat[:, q, :].gather(-1, src[None, :, None].expand(pat.shape[0], -1, 1))[..., 0].mean().item()
    att[f"{l}.{h}"] = dict(max_weight=r(maxw), weight_on_answer_position=r(on_ans),
                           zero_ablation_logit_diff_drop=r(base["logit_diff"] - abl([(l, h)], "zero")["logit_diff"]),
                           zero_ablation_acc=r(abl([(l, h)], "zero")["acc"]))
res["attention_vs_ablation"] = att

# traps 2: input-gradient saliency, wired against randomised ---------------------
def saliency(m, t, qpos):
    """gradient of (right logit minus mean other logit) at query position qpos with respect to the stream entering block 0,
    L2 norm per position; normalised to sum to 1 over positions."""
    x0 = (m.W_E[t] + m.W_pos[: t.shape[1]][None]).detach().clone().requires_grad_(True)
    def rep(x, hook): return x0
    with torch.enable_grad():
        lg = m.run_with_hooks(t, fwd_hooks=[("blocks.0.hook_resid_pre", rep)])
        tgt = t[:, qpos + 1]
        right = lg[:, qpos].gather(-1, tgt[:, None])[:, 0]
        other = (lg[:, qpos, 1:].sum(-1) - right) / (W.NV - 2)
        (right - other).sum().backward()
    g = x0.grad.norm(dim=-1)[:, : qpos + 1]
    return (g / g.sum(-1, keepdim=True)).detach()
ts = W.batch(200, seed=21); qpos = W.HALF + 6                           # a query in the repeated half
# the positions the mechanism uses: the query (qpos), the earlier copy of the query's token (qpos - HALF),
# the answer's earlier position (qpos - HALF + 1) and the position before it that 0.0 reads (qpos - HALF, same as the copy)
s_w = saliency(model, ts, qpos)
def for_model(m, q=qpos):
    for p in m.parameters(): p.requires_grad_(False)
    return saliency(m, ts, q)
s_r = [for_model(m) for m in rands]
def spearman(a, b):
    ra = a.argsort(-1).argsort(-1).float(); rb = b.argsort(-1).argsort(-1).float()
    ra -= ra.mean(-1, keepdim=True); rb -= rb.mean(-1, keepdim=True)
    return ((ra * rb).sum(-1) / (ra.norm(dim=-1) * rb.norm(dim=-1))).mean().item()
key_pos = [qpos - W.HALF, qpos - W.HALF + 1, qpos]
sal = dict(query_position=qpos, positions_the_mechanism_uses=key_pos,
           wired_share_on_those=r(s_w[:, key_pos].sum(-1).mean().item()),
           randomised_share_on_those=[r(s[:, key_pos].sum(-1).mean().item()) for s in s_r],
           uniform_share=r(3 / (qpos + 1)),
           wired_mean_map=[r(v, 3) for v in s_w.mean(0).tolist()],
           randomised_mean_map_seed0=[r(v, 3) for v in s_r[0].mean(0).tolist()],
           rank_corr_wired_vs_randomised=[r(spearman(s_w, s)) for s in s_r])
# the same shares at every query of the repeated half that has an answer (positions 13 to 23)
byq = {}
for q_ in range(W.HALF + 1, 2 * W.HALF):
    kp = [q_ - W.HALF, q_ - W.HALF + 1, q_]
    sw = saliency(model, ts, q_); srs = [for_model(m, q_) for m in rands]
    byq[str(q_)] = dict(wired=r(sw[:, kp].sum(-1).mean().item()), randomised=[r(x[:, kp].sum(-1).mean().item()) for x in srs], uniform=r(3 / (q_ + 1)))
sal["by_query_position"] = byq
res["saliency"] = sal
res["meta"] = dict(n_sequences=2000, data_seed=1, randomised_seeds=[100, 101, 102], probe_sequences="600 train (seed 11), 600 test (seed 12)",
                   note="wired model from src/world/wired.py; read only")
json.dump(res, open(os.path.join(OUT, "wired_checks.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "saliency"}, indent=1)[:4000]); print(json.dumps({k: v for k, v in sal.items() if "map" not in k}))
