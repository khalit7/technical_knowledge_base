"""run_robin.py: everything lesson 0 says about robin, on one sentence and on held-out stories -> out/robin.json.
sh gpu1.sh arch-l0 <llm_training venv>/bin/python run_robin.py   (about a minute on one RTX 5090; float32)"""
import json, os, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../topic_llm_training_and_post_training/src/world")); sys.path.insert(0, H)
import common as C, tiny_gpt as TG, lens
torch.set_grad_enabled(False); torch.set_num_threads(4)
m = C.load("robin-base"); W = m.wte.weight; dev = "cuda"
r5 = lambda v: [round(float(x), 5) for x in v]
out = dict(torch=torch.__version__, params=m.param_groups())
say = lambda i: C.decode([int(i)]) if int(i) else "<|endoftext|>"
MAIN = "The dog wanted the bone, so Tim threw the"
ids_of = lambda s: [C.EOT] + C.encode(s)


def look(s, target=None, k=10):
    ids = ids_of(s); lg, _, _, rec = m(torch.tensor([ids], device=dev), record="hidden")
    p = lg[0, -1].float().softmax(-1); t = p.topk(k)
    tid = C.encode(target)[0] if target else int(t.indices[0]); assert target is None or len(C.encode(target)) == 1
    d = dict(text=s, ids=ids, pieces=[say(i) for i in ids], top=[[say(i), int(i), round(float(v), 5)] for v, i in zip(*t)], target=say(tid), p_target=round(float(p[tid]), 5))
    d["lens"] = []
    for h in rec["hidden"]:
        z = m.ln_f(h[0, -1]) @ W.T; q = z.softmax(-1); u = q.topk(3)
        d["lens"].append(dict(top=[[say(i), round(float(v), 4)] for v, i in zip(*u)], rank=int((z > z[tid]).sum()) + 1, p=round(float(q[tid]), 5)))
    return d, rec, lg


d, rec, lg = look(MAIN, " bone"); out["main"] = d
ids = d["ids"]; T = len(ids)
out["logits_top"] = [[say(i), round(float(v), 3)] for v, i in zip(*lg[0, -1].topk(5))]
out["embed"] = dict(first8={say(i) + f"@{j}": r5(W[i][:8]) for j, i in enumerate(ids)}, pos_last_first8=r5(m.wpe.weight[T - 1][:8]))
out["stream_len_last"] = r5([h[0, -1].norm() for h in rec["hidden"]])
the = [j for j, i in enumerate(ids) if say(i) == " the"]                       # the two "the"s: same row, different position
cs = torch.nn.functional.cosine_similarity
out["two_the"] = dict(at=the, cos_by_depth=r5([cs(h[0, the[0]], h[0, the[1]], dim=0) for h in rec["hidden"]]))
A = torch.stack([a[0, :, -1] for a in rec["attn"]])                          # (layer, head, position): where the last token looks
b = ids.index(C.encode(" bone")[0]); top = A[:, :, b].flatten().argsort(descending=True)[:6]
out["attn_last"] = dict(word_at=b, heads=[dict(block=int(i) // 8 + 1, head=int(i) % 8 + 1, row=r5(A[int(i) // 8, int(i) % 8])) for i in top],
                        mean_by_block=[r5(a.mean(0)) for a in A], share_on_word_by_block=r5(A[:, :, b].mean(1)))
out["swap"] = [look(MAIN.replace("the bone", "the " + w), " " + w)[0] for w in ("ball", "stick", "bone")]
out["fact_like"] = look("Once upon a time, there was a little girl named", " Lily")[0]

# the guess at every position, and the loop: append the likeliest token and run again
out["every_position"] = [[say(i), [[say(j), round(float(v), 4)] for v, j in zip(*q.topk(2))]] for i, q in zip(ids, lg[0].softmax(-1))]
x = list(ids)
for _ in range(14): x.append(int(m(torch.tensor([x], device=dev))[0][0, -1].argmax()))
out["continuation"] = C.decode(x)
# the last token's stream is a sum: the starting vector plus 16 additions. With the last norm's centring and scale held at their final
# values, each addition's push on score(bone) - score(ball) can be read off, and the pushes sum to the final gap exactly.
adds = {}
hk = [q.register_forward_hook(lambda mo, i, o, k=(l + 1, n): adds.__setitem__(k, (o[0] if isinstance(o, tuple) else o)[0, -1].clone())) for l, bl in enumerate(m.blocks) for n, q in (("attention", bl.mix), ("feed-forward", bl.ffn))]
z = m(torch.tensor([ids], device=dev), record="hidden"); [h.remove() for h in hk]
h0, hL = z[3]["hidden"][0][0, -1], z[3]["hidden"][-1][0, -1]
sc = ((hL - hL.mean()).pow(2).mean() + m.ln_f.eps).sqrt(); D = W[C.encode(" bone")[0]] - W[C.encode(" ball")[0]]
push = lambda v: float((((v - v.mean()) / sc) * m.ln_f.weight) @ D)
out["pushes"] = dict(start=push(h0), parts=[[k[0], k[1], push(v)] for k, v in adds.items()], total=float(z[0][0, -1][C.encode(" bone")[0]] - z[0][0, -1][C.encode(" ball")[0]]))
out["pushes"]["sum"] = out["pushes"]["start"] + sum(p[2] for p in out["pushes"]["parts"])
out["part_len"] = [[k[0], k[1], float(v.norm())] for k, v in adds.items()]
# is "the habit first, this sentence later" one sentence's accident? the same sentence with other things (chosen before looking)
OBJ = "stick bone toy rock hat shoe book fish apple cake car doll rope leaf box cup".split(); out["objects"] = []
for w in OBJ:
    if len(C.encode(" " + w)) > 1: out["objects"].append([w, None]); continue
    e = look(MAIN.replace("bone", w), " " + w)[0]
    out["objects"].append([w, dict(p=e["p_target"], top=e["top"][0][0], p_ball=next((t[2] for t in e["top"] if t[0] == " ball"), None), rank_by_depth=[l["rank"] for l in e["lens"]], top_by_depth=[l["top"][0][0] for l in e["lens"]])])

# turning parts off -------------------------------------------------------------------------------------------
va = C.load_bin("val"); tr = C.load_bin("train")
win = lambda src, a, n: torch.stack([torch.from_numpy(src[i * 256:i * 256 + 257].astype("int64")) for i in range(a, a + n)]).to(dev)
val = win(va, 0, 512)
loss = lambda: sum(m(x[:, :-1], x[:, 1:])[1].item() for x in val.split(64)) / len(val.split(64))
def off(mods, tup):
    return [q.register_forward_hook(lambda mo, i, o: (torch.zeros_like(o[0]), o[1]) if tup else torch.zeros_like(o)) for q in mods]
res = dict(base=dict(loss=loss()))
for name, mods, tup in (("no_attention", [q.mix for q in m.blocks], True), ("no_ffn", [q.ffn for q in m.blocks], False)):
    hk = off(mods, tup); res[name] = dict(loss=loss(), top=look(MAIN)[0]["top"][:5], p_bone=look(MAIN, " bone")[0]["p_target"]); [h.remove() for h in hk]
old = TG.attn_bias                                                            # hide one earlier word from every later word, in every block
def hide(col):
    def f(cfg, li, q, k, device, slopes=None):
        x = old(cfg, li, q, k, device, slopes).clone(); x[:, col + 1:, col] = float("-inf"); return x
    return f
for j in range(1, T - 1):
    TG.attn_bias = hide(j); e = look(MAIN, " bone")[0]; res.setdefault("hide", []).append([e["pieces"][j], e["p_target"], e["top"][:3]])
TG.attn_bias = old; out["off"] = res

# the lens on held-out stories ----------------------------------------------------------------------------------
streams = lambda x: m(x, record="hidden")[3]["hidden"]
out["lens_study"] = lens.study(streams, m.ln_f, W, win(tr, 0, 1600).split(32), win(va, 0, 400).split(20))
json.dump(out, open(os.path.join(H, "out/robin.json"), "w"), indent=1, ensure_ascii=False)
p = lambda k: print(k, json.dumps(out[k], ensure_ascii=False)[:2600])
for k in ("main","logits_top","stream_len_last","attn_last","every_position","continuation","pushes","part_len","objects","off"): p(k)
