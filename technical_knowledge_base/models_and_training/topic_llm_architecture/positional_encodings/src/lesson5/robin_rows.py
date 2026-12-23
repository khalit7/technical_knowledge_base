"""robin_rows.py: robin's learned place rows (robin-base, 256 places of 512 numbers), CPU -> out/robin_rows.json.
How alike two place rows are (cosine similarity) as a function of how far apart they are; their sizes against the token rows';
and what robin does at place 257 (its table has 256 rows)."""
import json, os, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
torch.set_num_threads(4)
m = C.load("robin-base", device="cpu"); P = m.wpe.weight.detach(); E = m.wte.weight.detach()[:4096]
U = P / P.norm(dim=1, keepdim=True); S = U @ U.T
by_d = [round(float(torch.diagonal(S, d).mean()), 4) for d in range(1, 256)]
out = dict(places=P.shape[0], width=P.shape[1], cfg=dict(pos=m.cfg.pos, max_pos=m.cfg.max_pos, ctx=m.cfg.ctx),
           cos_by_distance=by_d, cos_d1=by_d[0], cos_d10=by_d[9], cos_d50=by_d[49], cos_d100=by_d[99], cos_d200=by_d[199],
           place_norm_median=round(float(P.norm(dim=1).median()), 3), place_norm_first=round(float(P[0].norm()), 3),
           place_norm_range=[round(float(P[1:].norm(dim=1).min()), 3), round(float(P[1:].norm(dim=1).max()), 3)],
           token_norm_median=round(float(E.norm(dim=1).median()), 3),
           sim_matrix_every8=[[round(float(S[i, j]), 3) for j in range(0, 256, 8)] for i in range(0, 256, 8)])
try:
    m(torch.zeros(1, 257, dtype=torch.long))
except IndexError as e:
    out["place_257"] = str(e)
json.dump(out, open(os.path.join(H, "out/robin_rows.json"), "w"), indent=1)
print({k: v for k, v in out.items() if k not in ("cos_by_distance", "sim_matrix_every8")})
