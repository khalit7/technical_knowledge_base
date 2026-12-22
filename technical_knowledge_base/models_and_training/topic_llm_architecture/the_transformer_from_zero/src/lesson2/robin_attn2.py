"""robin_attn2.py: the robin numbers that need all of TinyStories validation, or that robin_attn.py did not record -> out/robin_attn2.json.
 - held-out loss (all validation windows, common.heldout_loss) as trained, with the division by sqrt(64) removed, and with heads split by a
   plain view (no transpose: tokens and heads mixed); robin's top guesses each way on lesson 0's sentence
 - the mask: "threw" changed to "ate"; how far each token's final vector moves
 - block 8: every head's weights from the last "the" (for the figure)
 - the guest's size (counted from its weights)   sh <root>/src/lesson0/gpu1.sh arch-l2 <venv>/bin/python robin_attn2.py"""
import json, os, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C, tiny_gpt as TG
import torch.nn.functional as F
torch.set_grad_enabled(False); torch.set_num_threads(4); dev = "cuda" if torch.cuda.is_available() else "cpu"
m = C.load("robin-base", dev); say = lambda i: C.decode([int(i)]) if int(i) else "(start)"
S = [C.EOT] + C.encode("The dog wanted the bone, so Tim threw the"); x = torch.tensor([S], device=dev); T = len(S)
out = dict(device=torch.cuda.get_device_name() if dev == "cuda" else "cpu", torch=torch.__version__)
top = lambda: [[say(i), round(float(v), 4)] for v, i in zip(*m(x)[0][0, -1].float().softmax(-1).topk(3))]
out["as_trained"] = dict(heldout=round(C.heldout_loss(m), 4), top=top())
for b in m.blocks: b.mix.scale = 1.0
out["no_division"] = dict(heldout=round(C.heldout_loss(m), 4), top=top())
for b in m.blocks: b.mix.scale = 1 / 8
# the wrong split: q, k, v cut by .view(B, H, T, 64) straight away
def wrong(self, xx, pos, cache=None, record=False):
    B_, T_, D_ = xx.shape
    q, k, v = (t(xx).view(B_, 8, T_, 64) for t in (self.q, self.k, self.v))
    y = F.scaled_dot_product_attention(q, k, v, is_causal=True, scale=self.scale)
    return self.o(y.transpose(1, 2).reshape(B_, T_, D_)), None
orig = TG.Attention.forward; TG.Attention.forward = wrong
out["wrong_split"] = dict(heldout=round(C.heldout_loss(m), 4), top=top()); TG.Attention.forward = orig
assert abs(C.heldout_loss(m, 64) - C.heldout_loss(m, 64)) < 1e-9
print(out, flush=True)
# the mask
x2 = x.clone(); j = S.index(C.encode(" threw")[0]); x2[0, j] = C.encode(" ate")[0]
h0 = m(x, record="hidden")[3]["hidden"][-1][0]; h1 = m(x2, record="hidden")[3]["hidden"][-1][0]
d = (h1 - h0).abs().max(-1).values
out["mask"] = dict(changed=j, tokens=[say(i) for i in S], move=[float(t) for t in d], top_after=[[say(i), round(float(v), 4)] for v, i in zip(*m(x2)[0][0, -1].softmax(-1).topk(3))])
print("mask", out["mask"])
# block 8, every head, from the last "the"
_, _, _, rec = m(x, record=True)
out["block8"] = [[round(float(t), 4) for t in rec["attn"][7][0, h, -1]] for h in range(8)]
out["block5"] = [[round(float(t), 4) for t in rec["attn"][4][0, h, -1]] for h in range(8)]
print("block8", out["block8"])
json.dump(out, open(os.path.join(H, "out/robin_attn2.json"), "w"), indent=1)
