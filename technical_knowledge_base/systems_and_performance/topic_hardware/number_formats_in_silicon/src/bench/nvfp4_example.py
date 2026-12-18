"""nvfp4_example.py: section 5's worked example (CPU only, no lock): 16 real weights of the 0.5B guest encoded in NVFP4.

  $P nvfp4_example.py        # writes ../out/nvfp4_example.json

The 16 numbers are the first 16 weights of row 0 of layer 0's query projection (model.layers.0.self_attn.q_proj.weight)
of Qwen2.5-0.5B-Instruct (revision 7ae557604adf67be50417f59c2c2f167def9a775, bf16, from the Hugging Face cache).
NVFP4 (NVIDIA, "Introducing NVFP4", 2025): one block of 16 values shares one scale stored in FP8 E4M3; each value is stored
in FP4 E2M1, whose magnitudes are 0, 0.5, 1, 1.5, 2, 3, 4, 6. Two levels: a per-tensor fp32 scale, tensor amax / (448 x 6),
then the block scale (block amax / 6) / per-tensor scale, rounded to E4M3; each value / scale is rounded to the nearest E2M1 magnitude (ties to the even
code, as torch's own casts do). For comparison: the same block with the per-tensor scale left at 1; fp8 e4m3 (one scale, amax / 448);
MXFP4 by OCP MX v1.0 section 6.3; and rows 0 to 63 of the tensor in NVFP4 (blocks of 16) and MXFP4 (blocks of 32).
"""
import json, math, os
import torch
from safetensors import safe_open

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.expanduser("~/.cache/huggingface/hub/models--Qwen--Qwen2.5-0.5B-Instruct/snapshots/"
                          "7ae557604adf67be50417f59c2c2f167def9a775/model.safetensors")
E2M1 = [0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0]


def to_e2m1(v):
    """Nearest E2M1 magnitude with the sign kept; ties go to the even code (code index even)."""
    a = abs(v)
    best = min(range(8), key=lambda i: (abs(a - E2M1[i]), i % 2))
    return math.copysign(E2M1[best], v), best


def e4m3(x):
    return float(torch.tensor(x).to(torch.float8_e4m3fn).float())


def nvfp4(vals, t_scale):
    """NVFP4, two levels: block scale = (block amax / 6) / per-tensor scale, rounded to e4m3; value = code x block scale x per-tensor scale."""
    amax = max(abs(v) for v in vals)
    b = e4m3(amax / 6.0 / t_scale)
    s = b * t_scale
    return [to_e2m1(v / s)[0] * s for v in vals], b, s


def mxfp4(vals):
    """OCP MX v1.0, section 6.3: X = largest power of two <= block amax, divided by the largest power of two of E2M1 (4);
    values above 6 after scaling are clamped to 6; nearest, ties to even."""
    amax = max(abs(v) for v in vals)
    X = 2.0 ** math.floor(math.log2(amax)) / 4.0
    return [to_e2m1(max(-6.0, min(6.0, v / X)))[0] * X for v in vals], X


def rel(q, v):
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(q, v)) / len(v)) / math.sqrt(sum(b * b for b in v) / len(v))


def main():
    with safe_open(SNAP, "pt") as f:
        w = f.get_tensor("model.layers.0.self_attn.q_proj.weight")
    W = w.float()
    t_amax = float(W.abs().max())
    t_scale = t_amax / (448.0 * 6.0)   # per-tensor fp32 scale, the rule PyTorch's own NVFP4 code uses (amax / 2,688)
    vals = [float(v) for v in W[0, :16]]
    amax = max(abs(v) for v in vals)
    q_nv, b_nv, s_nv = nvfp4(vals, t_scale)
    q1, b1, s1 = nvfp4(vals, 1.0)          # the same block with the per-tensor scale left at 1: the block scale is an e4m3 subnormal
    q_mx, X = mxfp4(vals)
    f8s = amax / 448.0
    rows = [{"value": v, "over_scale": v / s_nv, "e2m1": to_e2m1(v / s_nv)[0], "decoded": qn, "mxfp4_decoded": qm,
             "fp8_e4m3": e4m3(v / f8s) * f8s} for v, qn, qm in zip(vals, q_nv, q_mx)]
    # many blocks: rows 0 to 63 of the same tensor (896 x 64 = 57,344 weights), NVFP4 blocks of 16 against MXFP4 blocks of 32
    many = W[:64].reshape(-1).tolist()
    nv_all, mx_all = [], []
    for i in range(0, len(many), 16):
        nv_all += nvfp4(many[i:i + 16], t_scale)[0]
    for i in range(0, len(many), 32):
        mx_all += mxfp4(many[i:i + 32])[0]
    mx16 = []   # the MX scale rule on blocks of 16: separates the scale's precision from the block size
    for i in range(0, len(many), 16):
        mx16 += mxfp4(many[i:i + 16])[0]
    out = {"what": __doc__.strip().splitlines()[0], "tensor": "model.layers.0.self_attn.q_proj.weight[0, :16]",
           "tensor_amax": t_amax, "tensor_scale": t_scale, "amax": amax, "block_scale_e4m3": b_nv, "scale": s_nv,
           "scale_exact": amax / 6.0, "no_tensor_scale": {"block_scale_e4m3": b1, "error": rel(q1, vals)},
           "mx_scale": X, "rows": rows,
           "relative_rms_error": {"nvfp4": rel(q_nv, vals), "mxfp4": rel(q_mx, vals), "fp8_e4m3": rel([r["fp8_e4m3"] for r in rows], vals)},
           "zeros": {"nvfp4": sum(1 for q in q_nv if q == 0), "mxfp4": sum(1 for q in q_mx if q == 0)},
           "many_blocks": {"weights": len(many), "nvfp4": rel(nv_all, many), "mxfp4": rel(mx_all, many), "mxfp4_blocks16": rel(mx16, many)},
           "bits": {"bf16": 16 * 16, "nvfp4": 16 * 4 + 8, "mxfp4_per_32": 32 * 4 + 8}}
    # section 1's worked instance: 0.1 and 100,000 rounded to each format by torch's own casts (e2m1 by to_e2m1 above,
    # saturating at 6); a cast that overflows is recorded as None
    strip = {}
    for v in (0.1, 100000.0):
        row = {"fp32": float(torch.tensor(v, dtype=torch.float32)), "bf16": float(torch.tensor(v).to(torch.bfloat16).float()),
               "fp16": float(torch.tensor(v).to(torch.float16).float()),
               "fp8_e4m3": float(torch.tensor(v).to(torch.float8_e4m3fn).float()),
               "fp8_e5m2": float(torch.tensor(v).to(torch.float8_e5m2).float()),
               "fp4_e2m1": to_e2m1(min(v, 6.0))[0] if v <= 6.0 else None}
        strip[str(v)] = {k: (x if x is None or math.isfinite(x) else None) for k, x in row.items()}
    out["strip"] = strip
    p = os.path.join(HERE, "../out/nvfp4_example.json")
    with open(p, "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({k: out[k] for k in out if k not in ("rows", "strip", "what")}, indent=1))
    for r in rows:
        print(f"{r['value']:+.5f} /s={r['over_scale']:+.3f} -> {r['e2m1']:+.1f} -> {r['decoded']:+.5f}   mx {r['mxfp4_decoded']:+.5f}  fp8 {r['fp8_e4m3']:+.5f}")


if __name__ == "__main__":
    main()
