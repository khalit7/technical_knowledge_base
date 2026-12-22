"""robin_ffn.py: what robin's feed-forward layers hold and do, on lesson 0's sentence and on held-out stories -> out/robin_ffn.json.
1. counts; the layer as a sum of units (two matrices against a loop over units, on the sentence).
2. the feed-forward push of lesson 0 (score of "bone" minus score of "ball", -4.25) split into its 16,384 units, and the strongest units removed
   (1, 10, 100, 1000) beside the same number of random units (10 draws), on the sentence and on lesson 0's 16 things (fixed before looking).
3. how many units wake per token, on held-out stories.
4. every unit's value read through the output table (its ten most pushed words, each side), and a rule fixed before looking: a side is
   readable if its ten words are more alike (mean cosine of their rows, lesson 1) than the ten words of 95% of random directions.
5. for the strongest "ball" unit and a few readable units: the held-out contexts that wake them most (their keys).
sh ../../../src/lesson0/gpu1.sh arch-l3 <llm_training venv>/bin/python robin_ffn.py   (about a minute)"""
import json, os, sys, random, torch, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
torch.set_grad_enabled(False); torch.set_num_threads(4); C.set_deterministic()
m = C.load("robin-base"); W = m.wte.weight; dev = "cuda"; NB, NU = len(m.blocks), m.blocks[0].ffn.up.out_features
say = lambda i: C.decode([int(i)]) if int(i) else "<|endoftext|>"
one = lambda w: C.encode(" " + w)[0]
out = dict(torch=torch.__version__, gpu=torch.cuda.get_device_name())
ffn_p = sum(p.numel() for b in m.blocks for p in b.ffn.parameters()); tot = sum(p.numel() for p in m.parameters())
att_p = sum(p.numel() for b in m.blocks for p in b.mix.parameters())
out["counts"] = dict(total=tot, ffn=ffn_p, attn=att_p, per_layer_ffn=ffn_p // NB, per_layer_attn=att_p // NB, units=NU, width=W.shape[1], blocks=NB)

# hooks: the units' outputs h (after GELU) at every block, and an optional mask that zeroes chosen units at the last position
HID = {}; MASK = {}
def pre(mo, i, l):
    h = i[0]
    if l in MASK and MASK[l] is not None:
        h = h.clone(); h[:, -1, MASK[l]] = 0
    HID[l] = h.detach()
    return (h,)
for l, b in enumerate(m.blocks): b.ffn.down.register_forward_pre_hook(lambda mo, i, l=l: pre(mo, i, l))
run = lambda ids: m(torch.tensor([ids], device=dev), record="hidden")

# 1. the layer as a sum of units, on the last "the" of block 5's input
SENT = "The dog wanted the bone, so Tim threw the"; ids = [C.EOT] + C.encode(SENT)
lg, _, _, rec = run(ids); b5 = m.blocks[4]
x = b5.n2(rec["hidden"][4][0, -1] + b5.mix(b5.n1(rec["hidden"][4]), torch.arange(len(ids), device=dev))[0][0, -1])
two = b5.ffn.down(F.gelu(b5.ffn.up(x), approximate="tanh"))
loop = torch.zeros_like(x)
for i in range(NU):
    loop += F.gelu(b5.ffn.up.weight[i] @ x, approximate="tanh") * b5.ffn.down.weight[:, i]
out["sum_of_units"] = dict(max_abs_diff=float((two - loop).abs().max()), size=float(two.norm()))

# 2. the push of every unit on score(thing) - score(ball) at the last token (last norm's centring and scale held at their final values)
def unit_pushes(ids, thing):
    MASK.clear(); lg, _, _, rec = run(ids); hL = rec["hidden"][-1][0, -1]
    sc = ((hL - hL.mean()).pow(2).mean() + m.ln_f.eps).sqrt(); D = W[one(thing)] - W[one("ball")]
    P = []
    for l, b in enumerate(m.blocks):
        V = b.ffn.down.weight                                  # (512, 2048): column i is unit i's value
        u = (((V - V.mean(0, keepdim=True)) / sc) * m.ln_f.weight[:, None]).T @ D      # each value's push per unit of activation
        P.append(HID[l][0, -1] * u)
    P = torch.stack(P)                                          # (8, 2048)
    z = lg[0, -1]; return P, float(z[one(thing)] - z[one("ball")]), lg[0, -1].float().softmax(-1)

def ablate(ids, thing, flat_idx):
    MASK.clear()
    for l in range(NB):
        s = [int(i) % NU for i in flat_idx if int(i) // NU == l]; MASK[l] = torch.tensor(s, device=dev, dtype=torch.long) if s else None
    lg = run(ids)[0][0, -1]; MASK.clear(); p = lg.float().softmax(-1)
    return dict(gap=round(float(lg[one(thing)] - lg[one("ball")]), 3), p_thing=round(float(p[one(thing)]), 4), p_ball=round(float(p[one("ball")]), 4))

P, gap, p0 = unit_pushes(ids, "bone"); fl = P.flatten(); order = fl.argsort()     # most negative first: strongest towards "ball"
cum = lambda k: round(float(fl[order[:k]].sum()), 3)
out["bone_units"] = dict(gap=round(gap, 3), ffn_total=round(float(fl.sum()), 3), by_block=[round(float(r.sum()), 3) for r in P],
    neg_total=round(float(fl[fl < 0].sum()), 3), pos_total=round(float(fl[fl > 0].sum()), 3), n_neg=int((fl < 0).sum()),
    top_ball=[cum(k) for k in (1, 10, 100, 1000)], top_bone=[round(float(fl[order.flip(0)[:k]].sum()), 3) for k in (1, 10, 100, 1000)],
    strongest=[[int(i) // NU + 1, int(i) % NU, round(float(fl[i]), 3)] for i in order[:10]],
    base=dict(gap=round(gap, 3), p_thing=round(float(p0[one("bone")]), 4), p_ball=round(float(p0[one("ball")]), 4)))
OBJ = "stick bone toy rock hat shoe book fish apple cake car doll rope leaf box cup".split()     # lesson 0's 16 things
KS = (1, 10, 100, 1000); rng = random.Random(0); res = {}
for w in OBJ:
    ii = [C.EOT] + C.encode(f"The dog wanted the {w}, so Tim threw the")
    P, g, p = unit_pushes(ii, w); fl = P.flatten(); order = fl.argsort()
    r = dict(base=dict(gap=round(g, 3), p_thing=round(float(p[one(w)]), 4), p_ball=round(float(p[one("ball")]), 4)), ffn_total=round(float(fl.sum()), 3))
    for k in KS:
        r[f"top{k}"] = ablate(ii, w, order[:k].tolist())
        r[f"rand{k}"] = [ablate(ii, w, rng.sample(range(NB * NU), k)) for _ in range(10)]
    res[w] = r
out["remove"] = res

# 3. how many units wake (GELU output above 0) per token, on 64 held-out windows
va = C.load_bin("val"); import numpy as np
wins = torch.from_numpy(np.stack([va[i * 256:i * 256 + 256].astype(np.int64) for i in range(64)])).to(dev)
MASK.clear(); m(wins); out["awake"] = [round(float((HID[l] > 0).float().mean()), 4) for l in range(NB)]
out["awake_big"] = [round(float((HID[l] > 0.5).float().mean()), 4) for l in range(NB)]

# 4. values read through the output table; the readability rule with its random-direction control
E = F.normalize(W[:4096], dim=-1); g = torch.Generator(device=dev).manual_seed(0)
def coh(u):
    z = u @ W[:4096].T; out_ = []
    for s in (z, -z):
        t = s.topk(10).indices; c = E[t] @ E[t].T; out_.append(float((c.sum() - 10) / 90))
    return out_
def words(u, k=8):
    z = u @ W[:4096].T; return [[say(i) for i in z.topk(k).indices], [say(i) for i in (-z).topk(k).indices]]
rnd = []
for _ in range(2000):
    u = torch.randn(W.shape[1], device=dev, generator=g); rnd.append(max(coh(u)))
thr = sorted(rnd)[int(0.95 * len(rnd))]
units = []
for l, b in enumerate(m.blocks):
    V = b.ffn.down.weight; U = (V - V.mean(0, keepdim=True)) * m.ln_f.weight[:, None]
    for i in range(NU): units.append([l, i] + coh(U[:, i]))
pas = lambda r: max(r[2], r[3]) > thr
out["readable"] = dict(threshold=round(thr, 4), random_pass=round(sum(r > thr for r in rnd) / len(rnd), 4),
                       by_block=[round(sum(pas(r) for r in units if r[0] == l) / NU, 4) for l in range(NB)], all=round(sum(pas(r) for r in units) / len(units), 4),
                       pos_side=round(sum(r[2] > thr for r in units) / len(units), 4), neg_side=round(sum(r[3] > thr for r in units) / len(units), 4))
rs = random.Random(1); sample = rs.sample(units, 12)      # a random sample shown as it comes, in order
def card(l, i):
    b = m.blocks[l]; V = b.ffn.down.weight; u = (V[:, i] - V[:, i].mean()) * m.ln_f.weight; r = coh(u)
    return dict(block=l + 1, unit=i, coh=[round(r[0], 3), round(r[1], 3)], readable=[r[0] > thr, r[1] > thr], words=words(u))
out["sample"] = [card(r[0], r[1]) for r in sample]

# 5. keys: the held-out contexts that wake a unit most (2,000 windows, 512,000 tokens)
def keys(l, i, n=6):
    best = []
    for b0 in range(0, 2000, 250):
        w_ = torch.from_numpy(np.stack([va[j * 256:j * 256 + 256].astype(np.int64) for j in range(b0, b0 + 250)])).to(dev)
        MASK.clear(); m(w_); a = HID[l][:, :, i]
        v, ix = a.flatten().topk(n)
        for vv, j in zip(v, ix): best.append((float(vv), b0 + int(j) // 256, int(j) % 256))
    best.sort(reverse=True); res = []
    for v, wdw, t in best[:n]:
        row = va[wdw * 256:wdw * 256 + 256].astype(np.int64); lo = max(0, t - 9)
        res.append(dict(act=round(v, 3), context=C.decode([int(x) for x in row[lo:t]]), token=say(row[t]), next=say(row[t + 1]) if t + 1 < 256 else ""))
    return res
st = out["bone_units"]["strongest"][0]
out["ball_unit"] = dict(card(st[0] - 1, st[1]), keys=keys(st[0] - 1, st[1]), push=st[2])
out["sample_keys"] = [dict(block=c["block"], unit=c["unit"], keys=keys(c["block"] - 1, c["unit"], 4)) for c in out["sample"][:6]]
json.dump(out, open(os.path.join(H, "out/robin_ffn.json"), "w"), indent=1)
print(json.dumps({k: out[k] for k in ("counts", "sum_of_units", "bone_units", "awake", "readable")}, indent=0)[:4000])
