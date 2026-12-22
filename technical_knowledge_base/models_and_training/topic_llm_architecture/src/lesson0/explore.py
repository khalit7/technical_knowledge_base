"""explore.py: which short sentence does robin finish with confidence, and does it need an earlier word to do so?
Prints robin's top guesses for a list of candidates. Used once to choose the lesson's sentence (2026-12-22)."""
import os, sys, torch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../topic_llm_training_and_post_training/src/world"))
import common as C
torch.set_grad_enabled(False)
m = C.load("robin-base")
S = ["The dog saw a ball. He ran to the", "The dog ran to the ball. Tim threw the", "Tim threw the ball and the dog ran to catch the",
     "The dog dropped the ball, so Lily picked up the", "Lily kicked the ball and the dog chased the", "The dog wants the ball, so Tim throws the",
     "The dog wanted the ball, so Tim threw the", "The cat wanted the fish, so Tim gave her the", "Lily lost her hat, so she looked for her",
     "The dog wanted the stick, so Tim threw the", "The dog wanted the bone, so Tim threw the", "Lily was sad because she lost her",
     "Tim was hungry, so he ate the", "Lily opened the box and saw a", "Once upon a time, there was a little girl named",
     "The dog likes the red ball. Tim throws the", "The bird was cold, so Lily gave it a"]
for s in S:
    ids = [C.EOT] + C.encode(s)
    lg, _, _, rec = m(torch.tensor([ids], device="cuda"), record="hidden")
    p = lg[0, -1].float().softmax(-1); t = p.topk(6)
    W = m.wte.weight
    rk = []
    for h in rec["hidden"]:
        z = m.ln_f(h[0, -1]) @ W.T
        rk.append((C.decode([int(z.argmax())]), int((z > z[t.indices[0]]).sum()) + 1))
    print(len(ids), repr(s), [(C.decode([int(i)]), round(float(v), 3)) for v, i in zip(*t)]); print("    ", rk)
