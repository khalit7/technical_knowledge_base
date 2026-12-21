"""q8_group.py: section 1's stored group. The first 128 weights of row 0 of layer 0's down_proj matrix in the bf16 file,
stored in the AWQ file's format (4-bit codes 0 to 15, one fp16 scale and one 4-bit zero point per group of 128) by plain
rounding: scale = (max - min) / 15, zero point = round(-min / scale), code = clamp(round(w / scale) + zero, 0, 15).
(AWQ's own file also scales the weight columns before rounding, folding the inverse into the layer before, so its
stored codes do not map back to these bf16 numbers; the format is the same.) CPU only. Writes runs/q8_group.json.
"""
import json, os, glob
import numpy as np
from safetensors import safe_open

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
HUB = os.path.expanduser("~/.cache/huggingface/hub")
NAME = "model.layers.0.mlp.down_proj.weight"
for p in sorted(glob.glob(os.path.join(HUB, "models--Qwen--Qwen2.5-7B-Instruct", "snapshots", "*", "*.safetensors"))):
    with safe_open(p, "pt") as f:
        if NAME in f.keys():
            w = f.get_tensor(NAME)[0, :128].float().numpy().astype(np.float64)
            break
lo, hi = w.min(), w.max()
scale = float(np.float16((hi - lo) / 15))
zero = int(round(-lo / scale))
q = np.clip(np.round(w / scale) + zero, 0, 15).astype(int)
back = scale * (q - zero)
out = {"doc": __doc__, "tensor": NAME, "row": 0, "first": 128, "w": [round(float(x), 6) for x in w], "q": q.tolist(),
       "scale": scale, "zero": zero, "back": [round(float(x), 6) for x in back],
       "max_abs_error": float(np.abs(back - w).max()), "mean_abs_error": float(np.abs(back - w).mean()),
       "mean_abs_weight": float(np.abs(w).mean())}
json.dump(out, open(os.path.join(SRC, "runs", "q8_group.json"), "w"), indent=1)
print({k: v for k, v in out.items() if k not in ("w", "q", "back", "doc")})
