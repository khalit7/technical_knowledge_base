"""guest.py: what RoPE's pairs do in a trained model, the guest Qwen2.5-0.5B-Instruct (24 blocks, 14 query heads and 2 key heads of
width 64, so 32 rotating pairs per head; base 1,000,000), on card 1, float32 -> out/guest.json.
 sizes:   for every pair (pair i turns base^(-2i/64) radians per token: pair 0 fastest, pair 31 slowest), the average size of the queries'
          and the keys' two numbers in that pair, per block, before rotation (rotation does not change a pair's size), over 24 held-out
          children's stories; and each pair's share of the summed |q_i| |k_i| over all heads, blocks and tokens.
 remove:  take pairs out of every attention score (their two numbers set to 0 in every query, all blocks): the 8 fastest, the 8 slowest,
          8 middle ones, and 10 draws of 8 random pairs; loss on the 24 stories, and on the copy test (80 random tokens, then the same 80
          again; the second copy can be guessed only by finding the earlier copy and reading what came next: lesson 2), 5 seeds of 8 texts.
 config:  the guest's position settings read from its config.json.
Run: sh ../../../src/lesson0/gpu1.sh arch-l5 <venv>/bin/python guest.py"""
import json, os, random, sys, torch
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_grad_enabled(False); torch.set_num_threads(4); dev = "cuda"
N = "Qwen/Qwen2.5-0.5B-Instruct"
tk = AutoTokenizer.from_pretrained(N, local_files_only=True)
m = AutoModelForCausalLM.from_pretrained(N, local_files_only=True, dtype=torch.float32).to(dev).eval()
c = m.config; L = m.model.layers; NL = len(L); NH = c.num_attention_heads; HD = c.hidden_size // NH; NKV = c.num_key_value_heads; NP = HD // 2
theta = float(getattr(c, "rope_theta", None) or c.rope_parameters["rope_theta"])
out = dict(model=N, blocks=NL, heads=NH, kv_heads=NKV, head_width=HD, pairs=NP, rope_theta=theta, max_position_embeddings=c.max_position_embeddings,
           freq=[theta ** (-2 * i / HD) for i in range(NP)], torch=torch.__version__)
va = C.load_bin("val"); eot = np.where(np.asarray(va[:3000000]) == C.EOT)[0]
stories = [C.decode(np.asarray(va[a + 1:b]).tolist()) for a, b in zip(eot[:-1], eot[1:])]
stories = [s for s in stories if 600 < len(s) < 1500][:24]
story_ids = [tk(s, return_tensors="pt").input_ids.to(dev) for s in stories]
out["n_stories"] = len(story_ids); out["story_tokens"] = int(sum(x.shape[1] for x in story_ids))
# ---- sizes per pair (rotate-half layout: pair i is numbers i and i + 32 of a head)
cap = {}
hk = [L[l].self_attn.q_proj.register_forward_hook(lambda mo, i, o, l=l: cap.__setitem__(("q", l), o)) for l in range(NL)] + \
     [L[l].self_attn.k_proj.register_forward_hook(lambda mo, i, o, l=l: cap.__setitem__(("k", l), o)) for l in range(NL)]
qs = torch.zeros(NL, NP, device=dev); ks = torch.zeros(NL, NP, device=dev); qk = torch.zeros(NL, NP, device=dev); n = 0
for x in story_ids:
    m(x)
    for l in range(NL):
        q = cap[("q", l)][0].view(-1, NH, HD); k = cap[("k", l)][0].view(-1, NKV, HD)
        qn = (q[..., :NP] ** 2 + q[..., NP:] ** 2).sqrt(); kn = (k[..., :NP] ** 2 + k[..., NP:] ** 2).sqrt()     # (T, heads, pairs)
        qs[l] += qn.mean(1).sum(0); ks[l] += kn.mean(1).sum(0)
        kr = kn.repeat_interleave(NH // NKV, 1)                                                                     # each query head's key head
        qk[l] += (qn * kr).mean(1).sum(0)
    n += x.shape[1]
[h.remove() for h in hk]
qs /= n; ks /= n; qk /= n
share = (qk.sum(0) / qk.sum()).cpu().numpy()
out["sizes"] = dict(q=[[round(float(v), 3) for v in r] for r in qs], k=[[round(float(v), 3) for v in r] for r in ks],
                    share=[round(float(v), 4) for v in share], share_fast8=round(float(share[:8].sum()), 4), share_slow8=round(float(share[-8:].sum()), 4),
                    share_mid8=round(float(share[12:20].sum()), 4))
print("share by pair", [round(float(v), 3) for v in share], flush=True)
# ---- remove pairs from every score
def silence(pairs):
    idx = torch.tensor([p for p in pairs] + [p + NP for p in pairs], device=dev)
    def hook(mo, i, o):
        o = o.view(*o.shape[:-1], NH, HD).clone(); o[..., idx] = 0; return o.view(*o.shape[:-2], NH * HD)
    return [L[l].self_attn.q_proj.register_forward_hook(hook) for l in range(NL)]
Lc = 80
def seqs(seed, n=8):
    g = torch.Generator().manual_seed(seed); r = torch.randint(1000, 100000, (n, Lc), generator=g); return torch.cat([r, r], 1).to(dev)
def measure(pairs):
    hk = silence(pairs) if pairs else []
    t = k = 0.0
    for x in story_ids:
        lp = m(x).logits[0, :-1].log_softmax(-1); t += float(-lp.gather(-1, x[0, 1:, None]).sum()); k += x.shape[1] - 1
    sec = []
    for s in (1, 2, 3, 4, 5):
        X = seqs(s); nll = -m(X).logits[:, :-1].log_softmax(-1).gather(-1, X[:, 1:, None])[..., 0]; sec.append(float(nll[:, Lc:].mean()))
    [h.remove() for h in hk]
    return dict(pairs=list(pairs), story=round(t / k, 4), copy2=round(float(np.mean(sec)), 3))
res = dict(none=measure([]), fast8=measure(range(0, 8)), slow8=measure(range(NP - 8, NP)), mid8=measure(range(12, 20)),
           fast4=measure(range(0, 4)), slow16=measure(range(NP - 16, NP)), fast16=measure(range(0, 16)))
rr = random.Random(55); res["random8"] = [measure(sorted(rr.sample(range(NP), 8))) for _ in range(10)]
out["remove"] = res
for k_, v in res.items(): print(k_, v if isinstance(v, dict) else [(x["story"], x["copy2"]) for x in v], flush=True)
json.dump(out, open(os.path.join(H, "out/guest.json"), "w"), indent=1)
