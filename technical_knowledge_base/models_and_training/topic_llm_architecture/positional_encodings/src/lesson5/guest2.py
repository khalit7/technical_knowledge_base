"""guest2.py: which rotating pairs a head uses to decide where to look, in the guest Qwen2.5-0.5B-Instruct (card 1, float32) -> out/guest2.json.
Queries and keys are taken from every block (q_proj and k_proj outputs), rotated here exactly as the model does (rotate-half, base 1,000,000,
places 0, 1, 2, ...), and each head's weights recomputed (checked against the model's own weights). A score is a sum over the 32 pairs, so
each pair's share of it can be read, and pairs can be left out of one head's scores without touching anything else.
 previous-token heads: on 24 held-out children's stories, each head's average weight on the token just before the asking one (asking
          tokens from the 9th on); the heads above 0.5. For them: how much of the score margin (score of the previous token minus the
          average score of the others) each band of pairs gives; and the weight on the previous token with the 8 fastest, 8 slowest, or
          8 random pairs (10 draws) left out of that head's scores.
 copying heads: lesson 2's 12 best copying heads (src/lesson2/out/guest.json of the_transformer_from_zero) on the copy test (80 random
          tokens, then the same 80): the same margin and the same removals, for the weight on the token after the earlier copy.
Run: sh ../../../src/lesson0/gpu1.sh arch-l5 <venv>/bin/python guest2.py"""
import json, os, random, sys, torch
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_grad_enabled(False); torch.set_num_threads(4); dev = "cuda"
N = "Qwen/Qwen2.5-0.5B-Instruct"
tk = AutoTokenizer.from_pretrained(N, local_files_only=True)
m = AutoModelForCausalLM.from_pretrained(N, local_files_only=True, dtype=torch.float32, attn_implementation="eager").to(dev).eval()
c = m.config; L = m.model.layers; NL = len(L); NH = c.num_attention_heads; HD = c.hidden_size // NH; NKV = c.num_key_value_heads; NP = HD // 2; G = NH // NKV
theta = float(getattr(c, "rope_theta", None) or c.rope_parameters["rope_theta"])
inv = theta ** (-torch.arange(0, HD, 2, device=dev, dtype=torch.float32) / HD)
cap = {}
for l in range(NL):
    L[l].self_attn.q_proj.register_forward_hook(lambda mo, i, o, l=l: cap.__setitem__(("q", l), o[0]))
    L[l].self_attn.k_proj.register_forward_hook(lambda mo, i, o, l=l: cap.__setitem__(("k", l), o[0]))
def rot(x):  # x (T, heads, 64) -> rotated, as Qwen2 does
    T = x.shape[0]; a = torch.arange(T, device=dev, dtype=torch.float32)[:, None] * inv[None]; cos = torch.cat([a.cos(), a.cos()], -1)[:, None]; sin = torch.cat([a.sin(), a.sin()], -1)[:, None]
    return x * cos + torch.cat([-x[..., NP:], x[..., :NP]], -1) * sin
def qk(l, h):
    q = rot(cap[("q", l)].view(-1, NH, HD))[:, h]; k = rot(cap[("k", l)].view(-1, NKV, HD))[:, h // G]; return q, k
def pair_scores(q, k):  # (T, T, 32): each pair's part of every score, before the 1/8 scaling
    return (q[:, None, :NP] * k[None, :, :NP] + q[:, None, NP:] * k[None, :, NP:])
def weights(ps, keep):  # keep: bool (32,) pairs that count
    s = (ps * keep).sum(-1) / HD ** 0.5; T = s.shape[0]; s = s.masked_fill(torch.ones(T, T, device=dev, dtype=torch.bool).triu(1), float("-inf")); return s.softmax(-1)
FAST, SLOW = list(range(8)), list(range(NP - 8, NP)); rr = random.Random(7); RAND = [sorted(rr.sample(range(NP), 8)) for _ in range(10)]
def mask(drop):
    k = torch.ones(NP, device=dev); k[list(drop)] = 0; return k
def bands(v):  # v (32,) -> shares of the total by band
    t = float(v.sum()); return dict(fast8=round(float(v[:8].sum()) / t, 3), mid16=round(float(v[8:24].sum()) / t, 3), slow8=round(float(v[24:].sum()) / t, 3))
out = dict(model=N, rope_theta=theta, pairs=NP, fast=FAST, slow=SLOW, random=RAND)
# ---- stories: previous-token heads
va = C.load_bin("val"); eot = np.where(np.asarray(va[:3000000]) == C.EOT)[0]
stories = [C.decode(np.asarray(va[a + 1:b]).tolist()) for a, b in zip(eot[:-1], eot[1:])]
stories = [s for s in stories if 600 < len(s) < 1500][:24]
ids = [tk(s, return_tensors="pt").input_ids.to(dev) for s in stories]
prev = torch.zeros(NL, NH, device=dev); cnt = 0; check = 0.0
for x in ids:
    A = m(x, output_attentions=True).attentions; T = x.shape[1]; a = torch.arange(8, T, device=dev)
    for l in range(NL):
        prev[l] += A[l][0][:, a, a - 1].sum(-1)
    q, k = qk(5, 3); check = max(check, float((weights(pair_scores(q, k), mask([])) - A[5][0, 3]).abs().max()))
    cnt += len(a)
prev /= cnt; out["weights_check_maxdiff"] = check
ph = [(int(i) // NH, int(i) % NH, round(float(prev.flatten()[i]), 3)) for i in prev.flatten().argsort(descending=True) if float(prev.flatten()[i]) > 0.5]
out["prev_heads"] = ph; print("previous-token heads", ph, "check", check, flush=True)
def study(heads, texts, target, start):
    """heads [(l, h)]; target(T, a) -> the key place for asking places a; returns margin shares and the weight on the target under removals"""
    res = {}
    for l, h, *_ in heads:
        marg = torch.zeros(NP, device=dev); w = {k_: 0.0 for k_ in ["all", "no_fast8", "no_slow8"] + [f"no_rand{i}" for i in range(len(RAND))]}; n = 0
        for x in texts:
            m(x); T = x.shape[1]; q, k = qk(l, h); ps = pair_scores(q, k); a = torch.arange(start, T, device=dev); t = target(T, a)
            low = torch.ones(T, T, device=dev, dtype=torch.bool).tril() & ~torch.eye(T, device=dev, dtype=torch.bool)   # earlier tokens, not itself
            for i_, (ai, ti) in enumerate(zip(a.tolist(), t.tolist())):
                others = [j for j in range(ai + 1) if j != ti]
                marg += ps[ai, ti] - ps[ai, others].mean(0)
            for key, drop in [("all", [])] + [("no_fast8", FAST), ("no_slow8", SLOW)] + [(f"no_rand{i}", r) for i, r in enumerate(RAND)]:
                w[key] += float(weights(ps, mask(drop))[a, t].sum())
            n += len(a)
        r = {k_: round(v / n, 3) for k_, v in w.items()}
        rnd = sorted(r[f"no_rand{i}"] for i in range(len(RAND)))
        res[f"{l}.{h}"] = dict(margin=bands(marg.clamp(min=0)), margin_raw=[round(float(v) / n, 3) for v in marg], all=r["all"], no_fast8=r["no_fast8"], no_slow8=r["no_slow8"],
                              no_rand8_median=round(float(np.median(rnd)), 3), no_rand8_range=[rnd[0], rnd[-1]])
        print(l, h, res[f"{l}.{h}"]["margin"], r["all"], r["no_fast8"], r["no_slow8"], rnd[0], rnd[-1], flush=True)
    return res
out["prev"] = study(ph, ids, lambda T, a: a - 1, 8)
Lc = 80
def seqs(seed, n=8):
    g = torch.Generator().manual_seed(seed); r = torch.randint(1000, 100000, (n, Lc), generator=g); return torch.cat([r, r], 1).to(dev)
copy_top = json.load(open(os.path.join(H, "../../../the_transformer_from_zero/src/lesson2/out/guest.json")))["copy_top"][:12]
texts = [seqs(s)[i:i + 1] for s in (1, 2) for i in range(8)]
out["copy"] = study([(a, b) for a, b, _ in copy_top], texts, lambda T, a: a - Lc + 1, Lc)
json.dump(out, open(os.path.join(H, "out/guest2.json"), "w"), indent=1)
