"""lowrank.py: how many numbers of a token's keys and values does a trained model really need? -> out/lowrank.json. Card 0, float32.
For every attention layer, the keys and values a token keeps (robin: 8 key heads and 8 value heads of 64, 1,024 numbers, made from its
512-number normalised vector; the guest: 2 and 2 of 64, 256 numbers, keys taken before RoPE turns them) are replaced by their nearest
point in the r directions that carry the most of their spread (principal directions, centred, fitted on text the test never sees), in
every layer at once; then the loss on held-out text. No training: the model is not told about the change.
  robin (robin-base): fitted on 64 training windows (16,384 tokens); tested on the first 2,048 and the next 2,048 validation windows
  (the repeat; 524,288 tokens each).
  the guest (Qwen2.5-0.5B-Instruct): fitted on 96 stories of TinyStories validation (600 to 1,500 characters, after the first 48 used by
  guest.py); tested on guest.py's two sets of 24 stories (the repeat).
  python lowrank.py   (run with gpu0.sh)"""
import json, os, sys, time, torch
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
torch.set_grad_enabled(False); torch.set_num_threads(4); QK = os.environ.get("QUICK") == "1"; dev = "cpu" if QK else "cuda"; t0 = time.time()   # QUICK=1: a tiny dry run on the CPU, written nowhere
out = {}


def fit(acts, rs):
    """acts: (n, d). Returns the mean and, for each r, the projector onto the top r principal directions; and the share of spread kept."""
    x = acts.double(); mu = x.mean(0); u, s, _ = torch.linalg.svd((x - mu).T @ (x - mu) / len(x)); tot = s.sum()
    return mu.to(dev), {r: (u[:, :r] @ u[:, :r].T).to(dev) for r in rs}, {r: round(float(s[:r].sum() / tot), 5) for r in rs}


def hooks(mods_k, mods_v, P, r):
    """replace each layer's concatenated [k; v] by its projection (k first, then v), via forward hooks on the two linear maps."""
    hs = []; buf = {}
    for l, (mk, mv) in enumerate(zip(mods_k, mods_v)):
        mu, pr = P[l][0], P[l][1][r]; dk = mk.out_features
        def hk(mo, i, o, l=l): buf[l] = o; return o                     # keep k until v is computed
        def hv(mo, i, o, l=l, mu=mu, pr=pr, dk=dk):
            kv = torch.cat([buf[l], o], -1).double(); kv = mu + (kv - mu) @ pr; kv = kv.to(o.dtype)
            buf[l].copy_(kv[..., :dk]); return kv[..., dk:]
        hs += [mk.register_forward_hook(hk), mv.register_forward_hook(hv)]
    return hs


def collect(mods_k, mods_v, run):
    got = {l: [] for l in range(len(mods_k))}; tmp = {}; hs = []
    for l, (mk, mv) in enumerate(zip(mods_k, mods_v)):
        hs.append(mk.register_forward_hook(lambda mo, i, o, l=l: tmp.__setitem__(l, o)))
        hs.append(mv.register_forward_hook(lambda mo, i, o, l=l: got[l].append(torch.cat([tmp[l], o], -1).reshape(-1, tmp[l].shape[-1] + o.shape[-1]).float().cpu())))
    run(); [h.remove() for h in hs]
    return {l: torch.cat(v) for l, v in got.items()}


# ---------------------------------------------------------------- robin
m = C.load("robin-base", device=dev).eval(); m.float()
att = [b.mix for b in m.blocks]; mk, mv = [a.k for a in att], [a.v for a in att]
tr = C.load_bin("train"); idx = np.random.default_rng(0).choice((len(tr) - 1) // C.CTX, 4 if QK else 64, replace=False)
xb = torch.from_numpy(np.stack([tr[i * C.CTX:(i + 1) * C.CTX].astype(np.int64) for i in idx])).to(dev)
acts = collect(mk, mv, lambda: m(xb)); RS = [32, 64, 128, 256, 512]
P = {l: fit(a, RS) for l, a in acts.items()}
va = C.load_bin("val"); nwin = (len(va) - 1) // C.CTX


def robin_loss(lo, hi):
    tot = n = 0.0
    for s in range(lo, hi, 128):
        w = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in range(s, min(hi, s + 128))])).to(dev)
        tot += float(m(w[:, :-1], w[:, 1:])[1]) * (w.shape[0] * C.CTX); n += w.shape[0] * C.CTX
    return round(tot / n, 4)


R = dict(kept_numbers=1024, row=512, layers=8, fit_tokens=int(xb.numel()), test_tokens=2048 * C.CTX, ranks=RS,
         spread_kept={r: [P[l][2][r] for l in range(8)] for r in RS})
for part, (lo, hi) in (dict(first=(0, 4), second=(4, 8)) if QK else dict(first=(0, 2048), second=(2048, 4096))).items():
    R[part] = dict(full=robin_loss(lo, hi))
    for r in RS:
        hs = hooks(mk, mv, P, r); R[part][r] = robin_loss(lo, hi); [h.remove() for h in hs]
    print("robin", part, R[part], flush=True)
out["robin"] = R; del m; torch.cuda.empty_cache()

# ---------------------------------------------------------------- the guest
from transformers import AutoModelForCausalLM, AutoTokenizer
N = "Qwen/Qwen2.5-0.5B-Instruct"; tk = AutoTokenizer.from_pretrained(N, local_files_only=True); tk.padding_side = "right"
g = AutoModelForCausalLM.from_pretrained(N, local_files_only=True, dtype=torch.float32, attn_implementation="sdpa").to(dev).eval()
eot = np.where(np.asarray(va[:6000000]) == C.EOT)[0]
stories = [C.decode(np.asarray(va[a + 1:b]).tolist()) for a, b in zip(eot[:-1], eot[1:])]; stories = [s for s in stories if 600 < len(s) < 1500]
tests = dict(a=stories[:24], b=stories[24:48]); fits = stories[48:144]
if QK: tests, fits = dict(a=stories[:2], b=stories[24:26]), stories[48:52]
enc = lambda ss: (lambda e: (e.input_ids.to(dev), e.attention_mask.to(dev)))(tk(ss, return_tensors="pt", padding=True))
att = [l.self_attn for l in g.model.layers]; mk, mv = [a.k_proj for a in att], [a.v_proj for a in att]
fi, fa = enc(fits)
acts = collect(mk, mv, lambda: g(input_ids=fi, attention_mask=fa))
keep = fa.reshape(-1).bool().cpu(); acts = {l: a[keep] for l, a in acts.items()}                 # drop padding
RG = [16, 32, 64, 128, 192, 256]; P = {l: fit(a, RG) for l, a in acts.items()}


def guest_loss(ids, am):
    lp = g(input_ids=ids, attention_mask=am).logits[:, :-1].float().log_softmax(-1)
    nll = -lp.gather(-1, ids[:, 1:, None])[..., 0]; w = am[:, 1:].float(); return round(float((nll * w).sum() / w.sum()), 4)


Q = dict(kept_numbers=256, row=896, layers=24, fit_tokens=int(fa.sum()), ranks=RG, spread_kept={r: [P[l][2][r] for l in range(24)] for r in RG})
for part, ss in tests.items():
    ids, am = enc(ss); Q[part] = dict(full=guest_loss(ids, am), tokens=int(am.sum()))
    for r in RG:
        hs = hooks(mk, mv, P, r); Q[part][r] = guest_loss(ids, am); [h.remove() for h in hs]
    print("guest", part, Q[part], flush=True)
out["guest"] = Q; out["seconds"] = round(time.time() - t0, 1); out["torch"] = torch.__version__
if not QK: json.dump(out, open(os.path.join(H, "out/lowrank.json"), "w"), indent=1)
