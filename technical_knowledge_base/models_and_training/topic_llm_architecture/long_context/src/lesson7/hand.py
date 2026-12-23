"""hand.py: the numbers worked by hand in lesson 7 (CPU, no model).  python hand.py -> out/hand.json
wren's RoPE: head width 32, so 16 pairs; pair i turns by f_i = 10000^(-2i/32) radians per place (lesson 5).
For each pair: its wavelength (places per full turn), the turns it makes over the trained 256 places, and its angle at a distance of
255 (the longest seen in training) and of 2,047; then the frequency each stretching rule (factor 8) gives it, from tiny_gpt.rope_inv_freq,
the same function the runs use. Also: how often each distance occurs in one 256-token training window (256 - d query-key pairs)."""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../src/data"))
import torch
from tiny_gpt import rope_inv_freq
dim, base, L = 32, 10000.0, 256
plain = rope_inv_freq(dim, base, None)[0]
rules = {"linear8": None, "ntk8": rope_inv_freq(dim, base, {"type": "ntk", "factor": 8})[0],
         "yarn8": rope_inv_freq(dim, base, {"type": "yarn", "factor": 8, "orig_ctx": 256})[0]}
rows = []
for i in range(dim // 2):
    f = float(plain[i]); wl = 2 * math.pi / f
    r = dict(pair=i, freq=round(f, 6), wavelength=round(wl, 1), turns_in_256=round(L / wl, 3),
             angle_255=round(255 * f, 3), angle_2047=round(2047 * f, 3), seen_full_turn=L > wl,
             linear8=round(f / 8, 6), ntk8=round(float(rules["ntk8"][i]), 6), yarn8=round(float(rules["yarn8"][i]), 6))
    r["yarn8_divided_by"] = round(f / r["yarn8"], 2)
    r["ntk8_divided_by"] = round(f / r["ntk8"], 2)
    rows.append(r)
_, ms = rope_inv_freq(dim, base, {"type": "yarn", "factor": 8, "orig_ctx": 256})
pairs_total = L * (L + 1) // 2
dist = {d: L - d for d in (0, 1, 10, 100, 200, 250, 255)}
share_past_200 = sum(L - d for d in range(201, L)) / pairs_total
out = dict(pairs=rows, yarn_mscale=round(ms, 4), yarn_logit_factor=round(ms * ms, 4), pairs_in_window=pairs_total, dist_count=dist,
           share_past_200=round(share_past_200, 4), n_pairs_never_full_turn=sum(not r["seen_full_turn"] for r in rows))
json.dump(out, open(os.path.join(H, "out/hand.json"), "w"), indent=1)
for r in rows: print(r)
print({k: v for k, v in out.items() if k != "pairs"})
