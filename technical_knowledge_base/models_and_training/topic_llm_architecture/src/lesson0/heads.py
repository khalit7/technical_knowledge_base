"""heads.py: is where a head looks what it does, and how much of the feed-forward push is about this sentence? -> out/heads.json.
(a) Heads that read the named thing from the last token: silence one, or stop only the last token's read of the thing, for the 16 things.
(b) Every one of the 64 heads silenced in turn on the lesson's sentence.  (c) The attention and feed-forward pushes on
score(thing) - score(ball) in contexts that are not about throwing: the thing hidden, "ate the", "gave him the", and 200 story openings
ending in " the" that hold neither a throw nor any of the words.   sh gpu1.sh arch-l0 <llm_training venv>/bin/python heads.py"""
import json, os, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../topic_llm_training_and_post_training/src/world"))
import common as C, tiny_gpt as TG
torch.set_grad_enabled(False); torch.set_num_threads(4)
dev = "cuda" if torch.cuda.is_available() else "cpu"; m = C.load("robin-base", dev); W = m.wte.weight; old = TG.attn_bias; HD = 512 // 8
OBJ = "stick bone toy rock hat shoe book fish apple cake car doll rope leaf box cup".split(); one = lambda w: C.encode(" " + w)[0]; B = one("ball")
S = lambda w, end="threw the": [C.EOT] + C.encode(f"The dog wanted the {w}, so Tim {end}")


def run(ids, silence=None, noread=None, hide=None):
    """silence: (block, head); noread: (block, head, position) for the last token only; hide: a position no later token may read."""
    hk, adds, cur = [], [], [0]
    if silence:
        l, h = silence
        def pre(mo, i): x = i[0].clone(); x[..., (h - 1) * HD:h * HD] = 0; return (x,)
        hk.append(m.blocks[l - 1].mix.o.register_forward_pre_hook(pre))
    if noread or hide is not None:
        def bias(cfg, li, q, k, device, slopes=None):
            x = old(cfg, li, q, k, device, slopes).clone()
            if hide is not None: x[..., hide + 1:, hide] = float("-inf")
            if noread and li == noread[0] - 1:
                T = len(ids); x = x.expand(8, T, T).clone(); x[noread[1] - 1, -1, noread[2]] = float("-inf")   # (heads, asking, read)
            return x
        TG.attn_bias = bias
    for b in m.blocks:
        for q in (b.mix, b.ffn): hk.append(q.register_forward_hook(lambda mo, i, o: adds.append((o[0] if isinstance(o, tuple) else o)[0, -1].clone())))
    lg, _, _, rec = m(torch.tensor([ids], device=dev), record="hidden"); [h.remove() for h in hk]; TG.attn_bias = old
    return lg[0, -1], rec, adds


def push(rec, adds, t):
    hL = rec["hidden"][-1][0, -1]; sc = ((hL - hL.mean()).pow(2).mean() + m.ln_f.eps).sqrt(); D = W[t] - W[B]
    f = lambda v: float((((v - v.mean()) / sc) * m.ln_f.weight) @ D); P = [f(a) for a in adds]
    return round(sum(P[0::2]), 2), round(sum(P[1::2]), 2)


p = lambda z, t: round(float(z.softmax(-1)[t]), 3)
out = dict(heads={}, all64=[], push={})
for l, h in ((5, 8), (8, 4), (7, 7)):
    R = []
    for w in OBJ:
        ids, t = S(w), one(w); z, rec, _ = run(ids); a = run(ids, silence=(l, h))[0]; b = run(ids, noread=(l, h, 5))[0]
        R.append(dict(thing=w, weight=round(float(rec["attn"][l - 1][0, h - 1, -1, 5]), 3), p=p(z, t), ball=p(z, B), silent=p(a, t), silent_ball=p(a, B), noread=p(b, t), noread_ball=p(b, B)))
    out["heads"][f"{l}.{h}"] = R; print((l, h)); [print("  ", r) for r in R]
ids = S("bone"); z0 = run(ids)[0]
for l in range(1, 9):
    for h in range(1, 9):
        z = run(ids, silence=(l, h))[0]; out["all64"].append([l, h, p(z, one("bone")), p(z, B)])
print("silenced one at a time, lowest and highest p(bone)", sorted(out["all64"], key=lambda r: r[2])[:5], sorted(out["all64"], key=lambda r: -r[2])[:5])
# every head whose look at "bone" from the last token is stopped, one at a time: which ones help?
out["noread64"] = [[l, h, p(q := run(ids, noread=(l, h, 5))[0], one("bone")), p(q, B)] for l in range(1, 9) for h in range(1, 9)]
print("one look stopped, lowest p(bone)", sorted(out["noread64"], key=lambda r: r[2])[:6])
va = C.load_bin("val")[:600000]; import numpy as np
eot = np.where(va == C.EOT)[0]; bad = {B, one("threw"), one("throw"), *[one(w) for w in OBJ]}; ctx = []; the = one("the")
for a, e in zip(eot[:-1], eot[1:]):
    s = va[a:e].tolist(); k = [i for i, t in enumerate(s) if t == the and 8 < i < 100]
    if k and not bad & set(s[:k[-1] + 1]): ctx.append(s[:k[-1] + 1])
    if len(ctx) == 200: break
ordi = [run(s) for s in ctx]
for w in OBJ:
    t = one(w); r = {}
    for name, (ids, hide) in dict(named=(S(w), None), hidden=(S(w), 5), ate=(S(w, "ate the"), None), gave=(S(w, "gave him the"), None)).items():
        z, rec, ad = run(ids, hide=hide); r[name] = push(rec, ad, t)
    P = torch.tensor([push(rec, ad, t) for _, rec, ad in ordi]); r["ordinary"] = [round(x, 2) for x in P.mean(0).tolist()]; r["ordinary_ffn_negative"] = round(float((P[:, 1] < 0).float().mean()), 2)
    out["push"][w] = r; print(w, r)
# why the feed-forward total for "bone" moves when "bone" is hidden: how much is the last norm's changed spread?
def raw(rec, adds, t):
    hL = rec["hidden"][-1][0, -1]; sc = float(((hL - hL.mean()).pow(2).mean() + m.ln_f.eps).sqrt()); return sc, push(rec, adds, t)[1]
(_, r0, a0), (_, r1, a1) = run(S("bone")), run(S("bone"), hide=5); (s0, f0), (s1, f1) = raw(r0, a0, one("bone")), raw(r1, a1, one("bone"))
out["spread"] = dict(named=round(s0, 2), hidden=round(s1, 2), ffn_named=f0, ffn_hidden=f1, ffn_hidden_at_named_spread=round(f1 * s1 / s0, 2)); print("spread", out["spread"])
near = [w for w in ("catch", "caught", "balls", "tossed", "toss", "kick", "kicked", "throwing")]
out["openings_with"] = {w: sum(" " + w in C.decode(c[1:] if c[0] == C.EOT else c) for c in ctx) for w in near}; print(out["openings_with"], "any of catch, balls:", sum(any(" " + w in C.decode(c[1:]) for w in ("catch", "balls")) for c in ctx))
# head A (block 5, head 8): its own piece of the sum, against what the later layers do once it is silent
(z, rec, ad), (z2, rec2, ad2) = run(S("bone")), run(S("bone"), silence=(5, 8)); hL = rec["hidden"][-1][0, -1]; sc = ((hL - hL.mean()).pow(2).mean() + m.ln_f.eps).sqrt(); v = ad[8] - ad2[8]
out["headA"] = dict(own_piece=round(float((((v - v.mean()) / sc) * m.ln_f.weight) @ (W[one("bone")] - W[B])), 2), totals=push(rec, ad, one("bone")), totals_silent=push(rec2, ad2, one("bone"))); print("head A", out["headA"])
out["n_ordinary"] = len(ctx); json.dump(out, open(os.path.join(H, "out/heads.json"), "w"), indent=0)
