"""pushes.py: who pushes the last token towards the thing named in the sentence, and who towards " ball"? -> out/pushes.json.
The last token's stream is a sum: its starting row plus 16 additions (8 attention layers, 8 feed-forward layers). With the last norm's
centring and scale held at their final values, each addition's push on score(thing) - score(ball) can be read off, and the pushes add up
to the final gap exactly. Same sentence as run_robin.py, its 16 things (chosen before looking).
sh gpu1.sh arch-l0 <llm_training venv>/bin/python pushes.py   (seconds)"""
import json, os, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../topic_llm_training_and_post_training/src/world"))
import common as C, tiny_gpt as TG
torch.set_grad_enabled(False); torch.set_num_threads(4)
m = C.load("robin-base"); W = m.wte.weight; dev = "cuda"
OBJ = "stick bone toy rock hat shoe book fish apple cake car doll rope leaf box cup".split()
one = lambda w: C.encode(" " + w)[0]
out = {}
for w in OBJ:
    ids = [C.EOT] + C.encode(f"The dog wanted the {w}, so Tim threw the"); adds = {}
    hk = [q.register_forward_hook(lambda mo, i, o, k=(l + 1, n): adds.__setitem__(k, (o[0] if isinstance(o, tuple) else o)[0, -1].clone()))
          for l, b in enumerate(m.blocks) for n, q in (("attention", b.mix), ("feed-forward", b.ffn))]
    lg, _, _, rec = m(torch.tensor([ids], device=dev), record="hidden"); [h.remove() for h in hk]
    h0, hL = rec["hidden"][0][0, -1], rec["hidden"][-1][0, -1]
    sc = ((hL - hL.mean()).pow(2).mean() + m.ln_f.eps).sqrt(); D = W[one(w)] - W[one("ball")]
    push = lambda v: float((((v - v.mean()) / sc) * m.ln_f.weight) @ D)
    P = [[k[0], k[1], round(push(v), 3)] for k, v in adds.items()]
    z = lg[0, -1]
    out[w] = dict(start=round(push(h0), 3), parts=P, attention=round(sum(p[2] for p in P if p[1] == "attention"), 2),
                  feed_forward=round(sum(p[2] for p in P if p[1] != "attention"), 2), attention_last3=round(sum(p[2] for p in P if p[1] == "attention" and p[0] > 5), 2),
                  gap=round(float(z[one(w)] - z[one("ball")]), 2))
    assert abs(out[w]["start"] + sum(p[2] for p in P) - out[w]["gap"]) < .03
    print(w, {k: v for k, v in out[w].items() if k != "parts"})
json.dump(out, open(os.path.join(H, "out/pushes.json"), "w"), indent=0)
