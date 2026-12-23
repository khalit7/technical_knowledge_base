"""head_scores.py: what wren's heads do past the trained length (section 1's mechanism), on CPU.
  python head_scores.py   ->  out/head_scores.json
For each wren with RoPE trained at 256 (seeds 0, 1, 2) and each continued at 1,024 (plain RoPE, and with interpolation or
YaRN at s = 4, read with the rule they were trained with), read 16 windows of 2,048
held-out tokens with attention recorded, and per head:
  prev   the weight a query puts on the token just before it, averaged over queries at places 32 to 255 (inside) and
         1,024 to 2,047 (far);
  beyond the weight on keys further back than the trained length allowed (more than 255 places for the models trained at
         256, more than 1,023 for those trained at 1,024), the first token left out, for queries at places 1,024 to 2,047;
  sink   the weight on the first token, for queries inside (32 to 255) and far (1,024 to 2,047): many heads park weight there
         (lesson 2), so it is counted apart;
  last64 the weight on the last 64 tokens, for queries far.
The previous-token head is the head with the highest 'prev' inside 256. Places counted from 0. 4 CPU threads, a few minutes."""
import json, os, sys
import numpy as np, torch
torch.set_num_threads(4)
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD)
import common as C
from tiny_gpt import GPT, GPTConfig
BIG = os.path.expanduser("~/kb_data/llm_architecture/l7")
T, NW = 2048, 16
va = C.load_bin("val")
X = torch.from_numpy(np.stack([va[i * T:i * T + T].astype(np.int64) for i in range(NW)]))
d = torch.arange(T)[:, None] - torch.arange(T)[None, :]


@torch.no_grad()
def heads(name, tl, rule=None):
    m = GPT(GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, pos="rope", rope_scaling=rule, **C.LADDER["wren"]))
    m.load_state_dict(torch.load(os.path.join(BIG, name + ".pt"), map_location="cpu")); m.eval()
    prev_in, prev_far, beyond, near_far, sink_in, sink_far = 0, 0, 0, 0, 0, 0
    for b in range(0, NW, 2):
        rec = m(X[b:b + 2], record=True)[3]
        A = torch.stack(rec["attn"]).float()               # (L, B, H, T, T)
        p = torch.diagonal(A, offset=-1, dim1=-2, dim2=-1)  # weight on place t-1, index t-1
        prev_in = prev_in + p[..., 31:255].mean(-1).sum(1)          # queries 32..255
        prev_far = prev_far + p[..., 1023:2047].mean(-1).sum(1)     # queries 1,024..2,047
        far = A[..., 1024:, :]
        mask = (d[1024:] > tl - 1); mask[:, 0] = False
        beyond = beyond + (far * mask).sum(-1).mean(-1).sum(1)
        sink_in = sink_in + A[..., 32:256, 0].mean(-1).sum(1); sink_far = sink_far + far[..., 0].mean(-1).sum(1)
        near_far = near_far + (far * ((d[1024:] >= 0) & (d[1024:] < 64))).sum(-1).mean(-1).sum(1)
    n = NW
    pi, pf, be, nf, si, sf = prev_in / n, prev_far / n, beyond / n, near_far / n, sink_in / n, sink_far / n     # (L, H)
    l, h = divmod(int(pi.argmax()), pi.shape[1])
    return {"prev_head": [l, h], "prev_in": round(float(pi[l, h]), 3), "prev_far": round(float(pf[l, h]), 3),
            "beyond_mean": round(float(be.mean()), 3), "beyond_max": round(float(be.max()), 3),
            "last64_far_mean": round(float(nf.mean()), 3), "sink_in_mean": round(float(si.mean()), 3),
            "sink_far_mean": round(float(sf.mean()), 3)}


out = {}
for s in range(3):
    for name, tl, rule in ((f"rope_s{s}", 256, None), (f"cont_rope_s{s}_c1024_none", 1024, None),
                           (f"cont_rope_s{s}_c1024_linear4", 1024, {"type": "linear", "factor": 4}),
                           (f"cont_rope_s{s}_c1024_yarn4", 1024, {"type": "yarn", "factor": 4, "orig_ctx": 256})):
        out[name] = heads(name, tl, rule); print(name, out[name], flush=True)
json.dump(out, open(os.path.join(H, "out/head_scores.json"), "w"), indent=1)
