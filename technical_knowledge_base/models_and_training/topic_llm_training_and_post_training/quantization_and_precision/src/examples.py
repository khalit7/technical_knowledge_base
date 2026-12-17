"""examples.py: the lesson's worked examples on robin-sft's real weights (CPU, a few seconds; the world venv).

  OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python examples.py   -> out/examples.json

  w64        section 1 and 2: the first 64 weights of row 0 of block 0's query matrix (the first group of the first row
             of the first layer: chosen by that rule, not for how it looks), quantized to int4 with the scale of their
             group, of their row and of the whole matrix
  worst      section 2: the matrix whose largest weight is furthest above its typical weight (block 3's MLP down
             matrix), and the share of its weights each granularity stores as 0
  zero_point section 1: the input of block 0's MLP down matrix (the GELU's output) on the calibration chats: its range,
             and the int8 step with a symmetric scale against a scale and zero point
  sizes      section 4: robin-sft's bytes in bf16, int8 per channel and int4 per group of 64 (also with the token
             table in int4, the position table and LayerNorms in bf16)
  gptq_toy_cos section 6: the toy's H normalised, row 1
"""
import torch

import quant as Q
from quant import C

torch.set_num_threads(4)
m = C.load("robin-sft", "cpu")
res = {}

W = m.blocks[0].mix.q.weight.detach().float()
w = W[0, :64]
out = {"layer": "blocks.0.mix.q", "row": 0, "cols": "0-63", "weights": [round(float(v), 6) for v in w]}
for gran, src in (("group", w.reshape(1, -1)), ("channel", W[0:1]), ("tensor", W)):
    amax = float(src.abs().max())
    s = float(Q.bf16(torch.tensor(amax / 7)))
    q = torch.clamp(torch.round(w / s), -7, 7)
    deq = q * s
    out[gran] = {"amax": amax, "scale": s, "codes": [int(v) for v in q], "deq": [round(float(v), 6) for v in deq],
                 "zeros": int((q == 0).sum()), "rel_error": float((deq - w).norm() / w.norm()),
                 "max_abs_error": float((deq - w).abs().max())}
res["w64"] = out

stats = []
for nm, mod in Q.block_linears(m):
    X = mod.weight.detach().float()
    r = {"name": nm, "shape": list(X.shape), "absmax": float(X.abs().max()), "std": float(X.std())}
    for gran in ("tensor", "channel", "group"):
        qd = Q.quantize(X, 4, gran, 64)
        r["zeros_" + gran] = float((qd == 0).float().mean())
        r["err_" + gran] = float((qd - X).norm() / X.norm())
    stats.append(r)
res["layers"] = stats
worst = max(stats, key=lambda r: r["absmax"] / r["std"])
res["worst"] = worst
tot = sum(r["shape"][0] * r["shape"][1] for r in stats)
res["zeros_all"] = {g: sum(r["zeros_" + g] * r["shape"][0] * r["shape"][1] for r in stats) / tot for g in ("tensor", "channel", "group")}
res["block_linear_weights"] = tot

# zero point: GELU's output entering block 0's down matrix
seqs = Q.calib_examples(16)
box = []
h = m.blocks[0].ffn.down.register_forward_pre_hook(lambda mod, inp: box.append(inp[0].detach().reshape(-1, inp[0].shape[-1])))
with torch.no_grad():
    for s_ in seqs:
        m(torch.tensor([s_[:-1]]))
h.remove()
X = torch.cat(box)
lo, hi = float(X.min()), float(X.max())
res["zero_point"] = {"examples": len(seqs), "tokens": int(X.shape[0]), "min": lo, "max": hi,
                     "sym_step": max(abs(lo), abs(hi)) / 127, "asym_step": (hi - lo) / 255,
                     "asym_zero": round(-lo / ((hi - lo) / 255)),
                     "sym_codes_used_below_zero": int(round(abs(lo) / (max(abs(lo), abs(hi)) / 127)))}

N = sum(p.numel() for p in m.parameters())
nb = tot
emb = N - nb
res["sizes"] = {"params": N, "block_linear": nb, "other": emb,
                "bf16_bytes": 2 * N,
                "int8_channel_bytes": nb * (8 + 16 / 512) / 8 + 2 * emb,
                "int4_g64_bytes": nb * 4.25 / 8 + 2 * emb,
                "int4_g64_all_bytes": N * 4.25 / 8}
# the token table quantized too; the position table and the LayerNorm weights (small) stay bf16
keep = sum(p.numel() for n_, p in m.named_parameters() if n_ == "wpe.weight" or p.dim() == 1)
res["sizes"]["kept_bf16"] = keep
res["sizes"]["int4_g64_with_table_bytes"] = (N - keep) * 4.25 / 8 + 2 * keep

# section 6's GPTQ toy (the same six inputs as the figure): H = X^T X normalised, row 1 (how each input lines up
# with input 1), to set beside the moves H^-1 gives
Xt = torch.tensor([[1.0, 0.9, 0.2, -0.3], [0.8, 1.0, -0.1, 0.4], [-0.6, -0.7, 0.5, 0.1],
                   [0.3, 0.2, 0.9, -0.8], [-1.0, -0.8, -0.3, 0.2], [0.5, 0.6, 0.7, 0.6]], dtype=torch.float64)
Ht = Xt.T @ Xt
Hd = 2 * Ht + 0.01 * float((2 * Ht).diagonal().mean()) * torch.eye(4, dtype=torch.float64)   # GPTQ's 1% dampening
Hi = torch.linalg.inv(Hd)
res["gptq_toy_hinv_col"] = [round(float(Hi[0, j] / Hi[0, 0]), 3) for j in range(4)]   # move_j = -err * this
res["gptq_toy_cos"] = [round(float(Ht[0, j] / (Ht[0, 0] * Ht[j, j]).sqrt()), 3) for j in range(4)]
Q.save("examples", res)
print({k: v for k, v in res.items() if k not in ("w64", "layers")})
print("w64", {g: (res["w64"][g]["scale"], res["w64"][g]["zeros"], round(res["w64"][g]["rel_error"], 4)) for g in ("group", "channel", "tensor")})
