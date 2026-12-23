"""rope_check.py: the lesson's ten-line rope() against wren's own rotation (tiny_gpt.Rope, the trained RoPE wren, seed 0), and the
scores of one text placed at positions 1 to T and 101 to T + 100 (attention weights of every head and block compared). CPU, float32."""
import json, os, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import train_wren as TW
torch.set_num_threads(4); torch.set_grad_enabled(False)
def rope(x, pos, base=10000.0):
    d = x.shape[-1]
    theta = base ** (-torch.arange(0, d, 2) / d)
    ang = pos[:, None] * theta[None, :]
    cos, sin = ang.cos().repeat(1, 2), ang.sin().repeat(1, 2)
    x1, x2 = x[..., :d // 2], x[..., d // 2:]
    return x * cos + torch.cat([-x2, x1], -1) * sin
m = TW.load("rope", 0, "cpu"); R = m.blocks[0].mix.rope
x = torch.randn(2, 8, 256, 32); pos = torch.arange(256)
d1 = float((rope(x, pos.float()) - R(x, pos)).abs().max())
ids = torch.tensor([[TW.C.EOT] + TW.C.encode("Once, Tim threw the bone. The dog ran to get it, and Tim laughed.")])
a = m(ids, record=True)[3]["attn"]; b = m(ids, record=True, start=100)[3]["attn"]
d2 = max(float((x - y).abs().max()) for x, y in zip(a, b))
out = dict(rope_vs_wren=d1, shift100_max_weight_diff=d2, tokens=ids.shape[1])
json.dump(out, open(os.path.join(H, "out/rope_check.json"), "w"), indent=1); print(out)
