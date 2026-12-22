"""unit1690.py (CPU, seconds): robin's block 8, unit 1690 at the last "the" of lesson 0's sentence: what its value adds to "ball", "bone" and a few
dog words, relative to the mean token, with the last norm's scale held (as in robin_ffn.py) -> out/unit1690.json. Added in review round 2."""
import json, os, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
torch.set_grad_enabled(False); torch.set_num_threads(4)
m = C.load("robin-base", device="cpu"); W = m.wte.weight; A = {}
m.blocks[7].ffn.down.register_forward_pre_hook(lambda mo, i: A.__setitem__(0, i[0]))
ids = [C.EOT] + C.encode("The dog wanted the bone, so Tim threw the")
lg, _, _, rec = m(torch.tensor([ids]), record="hidden"); hL = rec["hidden"][-1][0, -1]
sc = ((hL - hL.mean()).pow(2).mean() + m.ln_f.eps).sqrt(); V = m.blocks[7].ffn.down.weight[:, 1690]
a = float(A[0][0, -1, 1690]); z = (W @ ((V - V.mean()) / sc * m.ln_f.weight)) * a; z = z - z.mean()
one = lambda w: C.encode(" " + w)[0]
out = dict(bent=round(a, 3), sd=round(float(z.std()), 3), **{w: round(float(z[one(w)]), 3) for w in ("ball", "bone", "barked", "wagged", "car", "drove")})
json.dump(out, open(os.path.join(H, "out/unit1690.json"), "w"), indent=1); print(out)
