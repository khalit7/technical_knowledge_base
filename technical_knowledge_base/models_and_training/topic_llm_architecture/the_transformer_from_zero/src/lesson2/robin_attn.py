"""robin_attn.py: everything lesson 2 says about robin's attention -> out/robin_attn.json.  Runs on the CPU (4 threads) or card 1.
 1. heads A (block 5, head 8) and B (block 8, head 4) on lesson 0's sentence: scores, weights, the size of each value, what each head writes
    and that vector's direct push on score(bone) - score(ball) (lesson 0's split: the last norm held at its final values)
 2. how wide raw scores are: std of q.k over held-out text, per head, before and after dividing by 8 = sqrt(64); robin with the division removed
 3. the mask: change a later token and see which outputs move; the shapes of one attention layer on the sentence
 4. copying: common tokens in a random order, repeated; loss on each copy; each head's weight on the place after the earlier copy;
    switch off the best heads beside the same number of random ones (several sequence seeds, several random draws)
 5. parking: each head's weight on the start token over held-out stories, and the size of the start token's value"""
import json, math, os, random, sys, torch
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C, tiny_gpt as TG
torch.set_grad_enabled(False); torch.set_num_threads(4)
dev = "cuda" if torch.cuda.is_available() else "cpu"
m = C.load("robin-base", dev); W = m.wte.weight; HD = 64; NH = 8; say = lambda i: C.decode([int(i)]) if int(i) else "(start)"
one = lambda w: C.encode(" " + w)[0]; BONE, BALL = one("bone"), one("ball")
out = dict(device=dev, torch=torch.__version__)
S = [C.EOT] + C.encode("The dog wanted the bone, so Tim threw the"); T = len(S); x = torch.tensor([S], device=dev)

# ---- capture each layer's normalised input (what attention reads) and the q, k, v of every head
cap = {}
hk = [b.n1.register_forward_hook(lambda mo, i, o, l=l: cap.__setitem__(l, o)) for l, b in enumerate(m.blocks)]
lg, _, _, rec = m(x, record="hidden"); [h.remove() for h in hk]
hL = rec["hidden"][-1][0, -1]; sc = ((hL - hL.mean()).pow(2).mean() + m.ln_f.eps).sqrt(); D = W[BONE] - W[BALL]
push = lambda v: float((((v - v.mean()) / sc) * m.ln_f.weight) @ D)
def qkv(l):
    a = m.blocks[l].mix; z = cap[l][0]
    return [t(z).view(T, NH, HD).transpose(0, 1) for t in (a.q, a.k, a.v)]          # each (heads, T, 64)
heads = {}
for name, (l, h) in dict(A=(5, 8), B=(8, 4)).items():
    q, k, v = qkv(l - 1); qh, kh, vh = q[h - 1], k[h - 1], v[h - 1]
    s = (qh[-1] @ kh.T) / 8; w = rec["attn"][l - 1][0, h - 1, -1]
    wo = m.blocks[l - 1].mix.o.weight[:, (h - 1) * HD:h * HD]                          # this head's slice of the output table (512, 64)
    write = wo @ (w @ vh); from_bone = wo @ (w[5] * vh[5])
    heads[name] = dict(block=l, head=h, raw=[round(float(t), 3) for t in qh[-1] @ kh.T], score=[round(float(t), 3) for t in s],
                       weight=[round(float(t), 4) for t in w], check=round(float((s.softmax(-1) - w).abs().max()), 7),
                       v_size=[round(float(t), 3) for t in vh.norm(dim=-1)], q_size=round(float(qh[-1].norm()), 3), k_size=[round(float(t), 3) for t in kh.norm(dim=-1)],
                       write_size=round(float(write.norm()), 3), write_push=round(push(write), 3), bone_part_push=round(push(from_bone), 3),
                       rest_push=round(push(write - from_bone), 3), cos_write_bone_row=round(float(torch.cosine_similarity(write, W[BONE], 0)), 3),
                       cos_write_ball_row=round(float(torch.cosine_similarity(write, W[BALL], 0)), 3))
    print(name, heads[name])
out["heads"] = heads; out["tokens"] = [say(i) for i in S]
out["p"] = dict(bone=round(float(lg[0, -1].softmax(-1)[BONE]), 4), ball=round(float(lg[0, -1].softmax(-1)[BALL]), 4))

# ---- 2. how wide raw scores are, on held-out stories
va = C.load_bin("val"); eot = np.where(np.asarray(va[:3000000]) == C.EOT)[0]
stories = [np.asarray(va[a:a + 128]).astype(np.int64) for a in eot[:400]]; stories = [s for s in stories if len(s) == 128][:64]
X = torch.tensor(np.stack(stories), device=dev); cap = {}
hk = [b.n1.register_forward_hook(lambda mo, i, o, l=l: cap.__setitem__(l, o)) for l, b in enumerate(m.blocks)]
_, _, _, recX = m(X, record=True); [h.remove() for h in hk]
mask = torch.tril(torch.ones(128, 128, dtype=torch.bool, device=dev))
raw_std = []; top_w = []
for l in range(8):
    a = m.blocks[l].mix; z = cap[l]; Bn = z.shape[0]
    q = a.q(z).view(Bn, 128, NH, HD).transpose(1, 2); k = a.k(z).view(Bn, 128, NH, HD).transpose(1, 2)
    r = (q @ k.transpose(-2, -1))[..., mask]                                            # every allowed score
    raw_std.append([round(float(r[:, h].std()), 2) for h in range(NH)])
    for scale in (1 / 8, 1.0):
        s = (q @ k.transpose(-2, -1) * scale).masked_fill(~mask, float("-inf")).softmax(-1)[..., 64:, :]   # rows with 65 to 128 keys
        top_w.append([l + 1, scale, round(float(s.max(-1).values.mean()), 3)])
out["raw_std"] = raw_std; out["raw_std_median"] = round(float(np.median(raw_std)), 2); out["top_weight"] = top_w
print("raw std median", out["raw_std_median"], "per block", raw_std); print(top_w)
# random unit-variance queries and keys: the spread of a dot product, and the largest weight with and without the division
g = torch.Generator().manual_seed(0); rnd = {}
for d in (1, 16, 64, 256):
    q = torch.randn(2000, d, generator=g); k = torch.randn(2000, 128, d, generator=g); s = (k @ q[:, :, None])[..., 0]
    rnd[d] = dict(std=round(float(s.std()), 2), top_unscaled=round(float(s.softmax(-1).max(-1).values.mean()), 3), top_scaled=round(float((s / math.sqrt(d)).softmax(-1).max(-1).values.mean()), 3))
out["random"] = rnd; print("random", rnd)
def heldout(n=256):
    l = 0.0
    for i in range(0, n, 64):
        xy = torch.from_numpy(np.stack([np.asarray(va[j * 256:j * 256 + 257]).astype(np.int64) for j in range(i, i + 64)])).to(dev)
        l += m(xy[:, :-1], xy[:, 1:])[1].item()
    return round(l / (n // 64), 4)
base_loss = heldout()
for b in m.blocks: b.mix.scale = 1.0
out["scale_removed"] = dict(windows=256, with_division=base_loss, without=heldout(),
                            p_bone_without=round(float(m(x)[0][0, -1].softmax(-1)[BONE]), 4))
for b in m.blocks: b.mix.scale = 1 / 8
print("scale removed", out["scale_removed"])

# ---- 3. the mask, and the shapes of one layer
y0 = m(x, record="hidden")[3]["hidden"][-1][0]; x2 = x.clone(); x2[0, 6] = C.encode(",")[0] if False else one("cat")
y1 = m(x2, record="hidden")[3]["hidden"][-1][0]
d = (y1 - y0).abs().max(-1).values; out["mask_test"] = dict(changed_position=6, changed_to="cat", before=float(d[:6].max()), after=[round(float(t), 3) for t in d[6:]])
print("mask", out["mask_test"])
a = m.blocks[0].mix; z = cap = None
z = m.blocks[0].n1(m.wte(x) + m.wpe(torch.arange(T, device=dev)))
q = a.q(z); qs = q.view(1, T, NH, HD); qt = qs.transpose(1, 2); k = a.k(z).view(1, T, NH, HD).transpose(1, 2); v = a.v(z).view(1, T, NH, HD).transpose(1, 2)
s = qt @ k.transpose(-2, -1) / 8; w = s.masked_fill(~torch.tril(torch.ones(T, T, dtype=torch.bool, device=dev)), float("-inf")).softmax(-1); y = w @ v
yy = y.transpose(1, 2).reshape(1, T, 512); o = a.o(yy); ref = a(z, torch.arange(T, device=dev))[0]
out["shapes"] = dict(x=list(z.shape), q=list(q.shape), view=list(qs.shape), transpose=list(qt.shape), scores=list(s.shape), out_heads=list(y.shape),
                     joined=list(yy.shape), o=list(o.shape), diff_vs_model=float((o - ref).abs().max()), params=4 * 512 * 512)
bad = qt.reshape(1, NH, T, HD)  # the wrong way: reshape straight to (1, heads, T, 64) without the transpose
out["shapes"]["wrong_split_differs"] = float((bad - q.view(1, NH, T, HD)).abs().max()) == 0.0 and bool((q.view(1, NH, T, HD) - qt).abs().max() > 0)
print("shapes", out["shapes"])

# ---- 4. copying: common tokens in a random order, repeated
cnt = np.bincount(np.asarray(va[:2000000]), minlength=4160); common = np.argsort(-cnt)[20:1020]
L = 50
def seqs(seed, n=16):
    r = np.random.default_rng(seed); s = torch.tensor(r.choice(common, (n, L))); return torch.cat([torch.zeros(n, 1, dtype=torch.long), s, s], 1).to(dev)
def copy_loss(ids, hook=None):
    lg = m(ids)[0]; nll = -lg.log_softmax(-1)[:, :-1].gather(-1, ids[:, 1:, None])[..., 0]
    return float(nll[:, :L - 1].mean()), float(nll[:, L + 1:].mean())       # first copy (after its first token), second copy (after its first token)
def ind_scores(ids):
    _, _, _, r = m(ids, record=True); q = torch.arange(L + 2, 2 * L + 1, device=dev)
    return torch.stack([a[:, :, q, q - L + 1].mean((0, 2)) for a in r["attn"]])   # (block, head)
def silence(hs):
    hk = []
    for l in set(a for a, _ in hs):
        hh = [b for a, b in hs if a == l]
        def pre(mo, i, hh=hh):
            z = i[0].clone()
            for b in hh: z[..., (b - 1) * HD:b * HD] = 0
            return (z,)
        hk.append(m.blocks[l - 1].mix.o.register_forward_pre_hook(pre))
    return hk
SEEDS = [1, 2, 3, 4, 5]
sc = torch.stack([ind_scores(seqs(s)) for s in SEEDS]).mean(0)
rank = [(int(i) // NH + 1, int(i) % NH + 1, round(float(sc.flatten()[i]), 3)) for i in sc.flatten().argsort(descending=True)]
out["copy_scores"] = [[l, h, v] for l, h, v in rank[:10]]; out["copy_score_all"] = [[round(float(t), 3) for t in r] for r in sc]
print("best copying heads", rank[:8])
story = torch.from_numpy(np.stack([np.asarray(va[j * 256:j * 256 + 257]).astype(np.int64) for j in range(1000, 1064)])).to(dev)
story_loss = lambda: float(m(story[:, :-1], story[:, 1:])[1])
def measure(hs):
    hk = silence(hs); r = [copy_loss(seqs(s)) for s in SEEDS]; st = story_loss(); [h.remove() for h in hk]
    return dict(first=[round(a, 3) for a, _ in r], second=[round(b, 3) for _, b in r], story=round(st, 4))
res = dict(none=measure([]))
allh = [(l, h) for l in range(1, 9) for h in range(1, 9)]
for n in (1, 3, 6):
    best = [(l, h) for l, h, _ in rank[:n]]; res[f"best{n}"] = dict(heads=best, **measure(best))
    rr = random.Random(n); draws = []
    for _ in range(10):
        hs = rr.sample([p for p in allh if p not in best], n); draws.append(dict(heads=hs, **measure(hs)))
    res[f"random{n}"] = draws
    print(n, res[f"best{n}"], [(np.mean(d["second"]).round(3), d["story"]) for d in draws])
out["copy"] = res

# ---- 5. parking on the start token, over 64 held-out stories (positions 16 to 127 asking)
st = torch.stack([a[0:64, :, 16:, 0].mean((0, 2)) for a in recX["attn"]])            # (block, head)
out["park"] = [[round(float(t), 3) for t in r] for r in st]
vs = []
for l in range(8):
    a = m.blocks[l].mix; z = m.blocks[l].n1(recX["hidden"][l]) if "hidden" in recX else None
out["park_max"] = [int(st.argmax()) // NH + 1, int(st.argmax()) % NH + 1, round(float(st.max()), 3)]
print("parking per block", out["park"], "max", out["park_max"])
json.dump(out, open(os.path.join(H, "out/robin_attn.json"), "w"), indent=1)
