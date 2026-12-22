"""guest.py: copying heads and parking heads in the guest, Qwen2.5-0.5B-Instruct (24 blocks, 14 heads of 64), on card 1, float32,
plain (eager) attention so the weights can be read -> out/guest.json.
 copying: random tokens (ids 1,000 to 100,000), 80 of them, then the same 80 again; loss on each copy; each head's weight on the place
          just after the earlier copy of the current token; switch off the best 5 and 12 heads beside 10 draws of as many random ones;
          the loss on ordinary text (24 held-out children's stories) with the same heads off. 5 seeds of sequences, 8 sequences each.
 parking: each block's weight on the first token (asking positions 8 on), and for the head that parks most in each block, the size of the
          first token's value against the median size of the others; the share of what the head moves that comes from the first token.
 sh <root>/src/lesson0/gpu1.sh arch-l2 <venv>/bin/python guest.py"""
import json, os, random, sys, torch
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_grad_enabled(False); torch.set_num_threads(4); dev = "cuda"
N = "Qwen/Qwen2.5-0.5B-Instruct"
tk = AutoTokenizer.from_pretrained(N, local_files_only=True)
m = AutoModelForCausalLM.from_pretrained(N, local_files_only=True, dtype=torch.float32, attn_implementation="eager").to(dev).eval()
L = m.model.layers; NL = len(L); c = m.config; NH = c.num_attention_heads; HD = c.hidden_size // NH; NKV = c.num_key_value_heads
out = dict(model=N, blocks=NL, heads=NH, head_width=HD, kv_heads=NKV, width=c.hidden_size, params=sum(p.numel() for p in m.parameters()), torch=torch.__version__)
va = C.load_bin("val"); eot = np.where(np.asarray(va[:3000000]) == C.EOT)[0]
stories = [C.decode(np.asarray(va[a + 1:b]).tolist()) for a, b in zip(eot[:-1], eot[1:])]
stories = [s for s in stories if 600 < len(s) < 1500][:24]
story_ids = [tk(s, return_tensors="pt").input_ids.to(dev) for s in stories]
out["n_stories"] = len(story_ids); out["story_tokens"] = int(sum(x.shape[1] for x in story_ids))
def story_loss():
    t = n = 0.0
    for x in story_ids:
        lp = m(x).logits[0, :-1].log_softmax(-1); t += float(-lp.gather(-1, x[0, 1:, None]).sum()); n += x.shape[1] - 1
    return round(t / n, 4)
Lc = 80
def seqs(seed, n=8):
    g = torch.Generator().manual_seed(seed); r = torch.randint(1000, 100000, (n, Lc), generator=g); return torch.cat([r, r], 1).to(dev)
def copy_loss(X):
    nll = -m(X).logits[:, :-1].log_softmax(-1).gather(-1, X[:, 1:, None])[..., 0]
    return float(nll[:, :Lc - 1].mean()), float(nll[:, Lc:].mean())          # first copy (tokens 2..80), second copy (all 80)
def silence(hs):
    hk = []
    for l in set(a for a, _ in hs):
        hh = [b for a, b in hs if a == l]
        def pre(mo, i, hh=hh):
            z = i[0].clone()
            for b in hh: z[..., b * HD:(b + 1) * HD] = 0
            return (z,)
        hk.append(L[l].self_attn.o_proj.register_forward_pre_hook(pre))
    return hk
SEEDS = [1, 2, 3, 4, 5]
sc = 0
for s in SEEDS:
    X = seqs(s); A = m(X, output_attentions=True).attentions; q = torch.arange(Lc, 2 * Lc - 1, device=dev)
    sc = sc + torch.stack([a[:, :, q, q - Lc + 1].mean((0, 2)) for a in A]) / len(SEEDS)    # (block, head); block counted from 0
rank = [(int(i) // NH, int(i) % NH, round(float(sc.flatten()[i]), 3)) for i in sc.flatten().argsort(descending=True)]
out["copy_top"] = rank[:16]; out["copy_n_over_0.3"] = int((sc > 0.3).sum()); print("copying heads", rank[:14], flush=True)
def measure(hs):
    hk = silence(hs); r = [copy_loss(seqs(s)) for s in SEEDS]; st = story_loss(); [h.remove() for h in hk]
    return dict(first=[round(a, 3) for a, _ in r], second=[round(b, 3) for _, b in r], story=st)
res = dict(none=measure([])); print("none", res["none"], flush=True)
allh = [(l, h) for l in range(NL) for h in range(NH)]
for n in (5, 12):
    best = [(l, h) for l, h, _ in rank[:n]]; res[f"best{n}"] = dict(heads=best, **measure(best)); rr = random.Random(100 + n); dr = []
    for _ in range(10):
        hs = rr.sample([p for p in allh if p not in best], n); dr.append(dict(heads=hs, **measure(hs)))
    res[f"random{n}"] = dr
    print(n, "best", res[f"best{n}"], "random", [(round(float(np.mean(d["second"])), 3), d["story"]) for d in dr], flush=True)
out["copy"] = res
# one example to draw: the loss at every position of one repeated sequence, with nothing off and with the best 12 off
X = seqs(1, 1); f = lambda: [round(float(v), 3) for v in -m(X).logits[0, :-1].log_softmax(-1).gather(-1, X[0, 1:, None])[:, 0]]
out["copy_example"] = dict(none=f()); hk = silence([(l, h) for l, h, _ in rank[:12]]); out["copy_example"]["best12"] = f(); [h.remove() for h in hk]
# ---- parking
cap = {}
def vhook(l):
    return L[l].self_attn.v_proj.register_forward_hook(lambda mo, i, o: cap.__setitem__(l, o))
park = torch.zeros(NL, NH); vs = [[] for _ in range(NL)]
for x in story_ids:
    hk = [vhook(l) for l in range(NL)]; A = m(x, output_attentions=True).attentions; [h.remove() for h in hk]
    for l, a in enumerate(A):
        park[l] += a[0, :, 8:, 0].mean(-1).cpu() / len(story_ids)
        v = cap[l][0].view(-1, NKV, HD).norm(dim=-1)                                    # (T, kv heads): size of each token's value
        w = a[0, :, 8:, :]                                                               # (heads, asking, keys)
        vh = v[:, torch.arange(NH) // (NH // NKV)].T                                     # (heads, T)
        moved = (w * vh[:, None, :])                                                     # weight times value size
        vs[l].append(dict(v0=vh[:, 0].cpu(), vmed=vh[:, 1:].median(-1).values.cpu(), share0=(moved[..., 0].sum(-1) / moved.sum((-1, -2))).cpu()))
out["park_by_block"] = [round(float(r.mean()), 3) for r in park]; out["park"] = [[round(float(t), 3) for t in r] for r in park]
pk = []
for l in range(NL):
    h = int(park[l].argmax()); v0 = float(np.mean([d["v0"][h] for d in vs[l]])); vm = float(np.mean([d["vmed"][h] for d in vs[l]])); sh = float(np.mean([d["share0"][h] for d in vs[l]]))
    pk.append(dict(block=l, head=h, weight=round(float(park[l, h]), 3), v_first=round(v0, 3), v_median_others=round(vm, 3), moved_share_first=round(sh, 3)))
out["park_heads"] = pk; print("parking by block", out["park_by_block"]); [print(p) for p in pk]
# switch off the 12 heads that park most, beside 10 draws of 12 random ones: does ordinary text care?
pr = [(int(i) // NH, int(i) % NH) for i in park.flatten().argsort(descending=True)[:12]]
out["park_off"] = dict(heads=pr, story=story_loss() if False else None)
hk = silence(pr); out["park_off"]["story"] = story_loss(); [h.remove() for h in hk]
rr = random.Random(7); out["park_off"]["random"] = []
for _ in range(10):
    hs = rr.sample([p for p in allh if p not in pr], 12); hk = silence(hs); out["park_off"]["random"].append(story_loss()); [h.remove() for h in hk]
print("park off", out["park_off"], flush=True)
json.dump(out, open(os.path.join(H, "out/guest.json"), "w"), indent=1)
