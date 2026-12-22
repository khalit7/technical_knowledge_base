"""neg_side.py (CPU, 4 threads): the negative side of the bend, added after the expert review of round 1 -> out/neg_side.json.
robin: per block, the share of GELU outputs above 0, exactly 0 and below 0, the lowest value, and the size of what the units below 0
write against those above 0 (mean norm over 32 held-out windows of 256 tokens); on lesson 0's sentence, the part of the feed-forward
push on bone minus ball that comes from units below 0 (the last norm held, as in robin_ffn.py).
guest: at the last token of the 74 known facts, the share of gated products SiLU(gate) * up below 0.
nice -n 15 <llm_training venv>/bin/python neg_side.py   (a few minutes)"""
import json, os, sys, torch, numpy as np, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
torch.set_grad_enabled(False); torch.set_num_threads(4)
out = {}
m = C.load("robin-base", device="cpu"); W = m.wte.weight; NB = len(m.blocks); HID = {}
for l, b in enumerate(m.blocks): b.ffn.down.register_forward_pre_hook(lambda mo, i, l=l: HID.__setitem__(l, i[0]))
va = C.load_bin("val"); X = torch.from_numpy(np.stack([va[i * 256:i * 256 + 256].astype(np.int64) for i in range(32)])); m(X)
rb = []
for l in range(NB):
    h = HID[l]; V = m.blocks[l].ffn.down.weight
    rb.append(dict(pos=round(float((h > 0).float().mean()), 4), zero=round(float((h == 0).float().mean()), 5), neg=round(float((h < 0).float().mean()), 4),
                   low=round(float(h.min()), 3), out_pos=round(float((h.clamp(min=0) @ V.T).norm(dim=-1).mean()), 2), out_neg=round(float((h.clamp(max=0) @ V.T).norm(dim=-1).mean()), 2)))
out["robin_blocks"] = rb
one = lambda w: C.encode(" " + w)[0]
ids = [C.EOT] + C.encode("The dog wanted the bone, so Tim threw the")
lg, _, _, rec = m(torch.tensor([ids]), record="hidden"); hL = rec["hidden"][-1][0, -1]
sc = ((hL - hL.mean()).pow(2).mean() + m.ln_f.eps).sqrt(); D = W[one("bone")] - W[one("ball")]
tot = neg = 0.0
for l, b in enumerate(m.blocks):
    V = b.ffn.down.weight; u = (((V - V.mean(0, keepdim=True)) / sc) * m.ln_f.weight[:, None]).T @ D; h = HID[l][0, -1]; p = h * u
    tot += float(p.sum()); neg += float(p[h < 0].sum())
out["robin_sentence"] = dict(ffn_push=round(tot, 3), from_below_zero=round(neg, 3))
del m
from transformers import AutoModelForCausalLM, AutoTokenizer
NAME = "Qwen/Qwen2.5-0.5B-Instruct"; tk = AutoTokenizer.from_pretrained(NAME, local_files_only=True)
g = AutoModelForCausalLM.from_pretrained(NAME, local_files_only=True, dtype=torch.float32).eval(); GP = {}
for l, L in enumerate(g.model.layers): L.mlp.down_proj.register_forward_pre_hook(lambda mo, i, l=l: GP.__setitem__(l, i[0][0, -1]))
FA = json.load(open(os.path.join(H, "inputs/facts.json"))); known = json.load(open(os.path.join(H, "out/guest_ffn.json")))["units"]
subs = {(u["subject"], u["answer"]) for u in known}; shares = []
for f in FA["facts"]:
    if (f[1], f[2]) not in subs: continue
    g(torch.tensor([tk(FA["templates"][f[0]].format(s=f[1]))["input_ids"]]))
    shares.append(float(torch.stack([GP[l] for l in range(len(g.model.layers))]).lt(0).float().mean()))
out["guest_gated_neg"] = dict(facts=len(shares), mean=round(float(np.mean(shares)), 4), lo=round(min(shares), 4), hi=round(max(shares), 4))
json.dump(out, open(os.path.join(H, "out/neg_side.json"), "w"), indent=1); print(json.dumps(out, indent=0))
