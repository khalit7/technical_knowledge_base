"""cost.py: the two costs that grow with length, for the guest (Qwen2.5-0.5B) and for wren, by formula (CPU, no model run).
  python cost.py  ->  out/cost.json
Work per token, counted as multiply-adds x 2 (FLOPs), forward pass only:
  weights:    2 x (learned numbers outside the token table)  + 2 x (the output layer: vocabulary x width)   (the same at every place)
  attention:  per layer, a query at place t scores t keys and averages t values, each a dot product of the head width per head:
              2 x t x (heads x head width) for the scores + the same for the values = 4 x t x heads x head width; x layers.
  In a prompt of T tokens, the average token reads (T + 1) / 2 places.
KV cache: per token, layers x 2 (a key and a value) x key-value heads x head width x 2 bytes (bf16)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
G = dict(layers=24, width=896, heads=14, kv_heads=2, head=64, ffn=4864, vocab=151936)
# learned numbers per block: q (896x896 + 896 bias), k and v (896x128 + 128 bias each), o (896x896), FFN 3 x 896 x 4864, two norms
blk = 896 * 896 + 896 + 2 * (896 * 128 + 128) + 896 * 896 + 3 * 896 * 4864 + 2 * 896
inside = G["layers"] * blk + 896                     # plus the final norm
emb = G["vocab"] * G["width"]
assert inside + emb == 494032768, inside + emb      # the world README's count (tied output layer)
w_flops = 2 * inside + 2 * emb                       # the output layer reuses the token table, but still runs once per token
att = lambda t: 4 * t * G["heads"] * G["head"] * G["layers"]
out = {"guest": {"learned_inside": inside, "embedding": emb, "weight_flops_per_token": w_flops, "rows": []}}
kv = G["layers"] * 2 * G["kv_heads"] * G["head"] * 2
out["guest"]["kv_bytes_per_token"] = kv
for T in (1024, 4096, 8192, 32768, 131072):
    a = att((T + 1) / 2)
    out["guest"]["rows"].append(dict(T=T, attn_flops_avg_token=round(a), attn_share=round(a / (a + w_flops), 3),
                                     prompt_attn_flops=round(a * T), prompt_weight_flops=w_flops * T,
                                     kv_mib=round(kv * T / 2**20, 1)))
out["guest"]["weights_bytes_bf16"] = 2 * (inside + emb)
out["guest"]["cache_equals_weights_at"] = round(2 * (inside + emb) / kv)
# wren, for the section on windows: 6 layers, 8 heads of 32, width 256
out["wren"] = {"attn_flops_per_token_full_T2048": 4 * 1024.5 * 256 * 6, "attn_flops_per_token_window64": 4 * 64 * 256 * 6}
json.dump(out, open(os.path.join(H, "out/cost.json"), "w"), indent=1)
for r in out["guest"]["rows"]: print(r)
print("kv bytes/token", kv, "weights bytes", out["guest"]["weights_bytes_bf16"], "cache = weights at", out["guest"]["cache_equals_weights_at"])
