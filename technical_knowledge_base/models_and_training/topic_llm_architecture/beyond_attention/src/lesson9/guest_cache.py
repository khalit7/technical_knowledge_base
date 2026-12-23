"""guest_cache.py: the guest's (Qwen2.5-0.5B-Instruct) cache, by hand from its config file, and what a fixed-size state of the
kind this lesson builds would take in its place (illustrative: one S and z per key-value head, 2 per layer, since S and z are built from keys and values only and the query heads that share a key head read the same S).
CPU only, reads config.json from the local Hugging Face cache (revision pinned).  -> out/guest_cache.json"""
import json, os
from huggingface_hub import hf_hub_download
H = os.path.dirname(os.path.abspath(__file__))
REV = "7ae557604adf67be50417f59c2c2f167def9a775"
c = json.load(open(hf_hub_download("Qwen/Qwen2.5-0.5B-Instruct", "config.json", revision=REV)))
layers, kvh, heads, width = c["num_hidden_layers"], c["num_key_value_heads"], c["num_attention_heads"], c["hidden_size"]
hd = width // heads; bytes_el = 2                                         # bf16, the dtype in the config
per_tok = 2 * layers * kvh * hd * bytes_el                                # keys and values, every layer
ctx = 32768
state = layers * kvh * (hd * hd + hd) * bytes_el                          # S (64 x 64) and z (64) per key-value head, every layer
out = dict(revision=REV, layers=layers, kv_heads=kvh, heads=heads, head_dim=hd, width=width, max_position=c["max_position_embeddings"], dtype=c["torch_dtype"],
           cache_bytes_per_token=per_tok, ctx=ctx, cache_bytes_ctx=per_tok * ctx, cache_mib_ctx=per_tok * ctx / 2**20,
           state_bytes=state, state_heads=kvh, state_mib=state / 2**20, equal_at_tokens=state / per_tok)
json.dump(out, open(os.path.join(H, "out/guest_cache.json"), "w"), indent=1); print(out)
