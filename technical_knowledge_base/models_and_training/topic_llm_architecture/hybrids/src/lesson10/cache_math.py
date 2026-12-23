"""cache_math.py: the memory sums of lesson 10, from configuration files (no model is run). -> out/cache_math.json
  guest      Qwen2.5-0.5B (lesson 9's numbers): 24 layers, 2 key heads of 64, 2 bytes a number: 2 x 2 x 64 x 2 = 512 bytes per token per
             layer. As built (24 attention layers), and as an illustrative hybrid with 1 attention layer in 4 (6 of 24) or in 8 (3 of 24),
             the other layers holding lesson 9's fixed-size memory (one S of 64 x 64 and one z of 64 per key head, 2 per layer, as lesson 9 now
             gives it: query heads that share a key head read the same S; 2 bytes each). At 32,768
             tokens (the guest's longest text) and 131,072 (128K, a length it was not built for: the sum only).
  wren8      the 8-block wren of this lesson: attention keeps 2 x 256 numbers per token per layer; the gated layer 8 heads x (32 x 32 + 32).
  granite    Granite-4.0-H-350M (config, revision dc555b6): 4 attention blocks of 4 key heads of 64, 28 Mamba-2 blocks of 48 heads x 32 x 128
             numbers of state plus the short convolution's 3 x 1,792 numbers; 2 bytes a number.
  published  cache per token of the attention layers of three released hybrids, from their configs, against the same model with every
             layer attention (2 bytes a number): Qwen3-Next-80B-A3B (12 of 48 layers; 2 key heads of 256), MiniMax-Text-01 (10 of 80;
             8 key heads of 128). Their fixed-size layers' state is left out here (lesson 9's calculator in beyond_attention sizes it)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
MiB = 1024 * 1024
LENS = [32768, 131072]


def guest():
    per_layer = 2 * 2 * 64 * 2                              # bytes per token per attention layer
    fixed = 2 * (64 * 64 + 64) * 2                          # bytes per fixed-size layer, any length (2 key heads)
    rows = []
    for name, n_attn in [("all attention", 24), ("1 in 4", 6), ("1 in 8", 3)]:
        n_fix = 24 - n_attn
        r = dict(name=name, attention_layers=n_attn, fixed_layers=n_fix, cache_bytes_per_token=n_attn * per_layer, fixed_bytes=n_fix * fixed,
                 fixed_mib=round(n_fix * fixed / MiB, 2), fixed_kib=round(n_fix * fixed / 1024))
        for L in LENS:
            r[f"cache_mib_{L}"] = round(n_attn * per_layer * L / MiB, 1)
            r[f"total_mib_{L}"] = round((n_attn * per_layer * L + n_fix * fixed) / MiB, 2)
        r["cache_mib_1024"] = round(n_attn * per_layer * 1024 / MiB, 2)
        if n_fix:
            r["equal_at_tokens"] = round(n_fix * fixed / (n_attn * per_layer))     # cache of the attention layers = all the fixed memory
        rows.append(r)
    return dict(bytes_per_token_per_layer=per_layer, fixed_bytes_per_layer=fixed, layers=24, rows=rows)


def local_global():
    """The guest's 24 layers redrawn with sliding-window ("local") layers and a few full ("global") ones, Gemma's two patterns:
    1 local to 1 global with a window of 4,096 tokens (Gemma 2) and 5 local to 1 global with 1,024 (Gemma 3). A local layer keeps at
    most `window` tokens' keys and values."""
    per_layer = 2 * 2 * 64 * 2; rows = []
    for name, n_glob, window in [("1:1, window 4,096", 12, 4096), ("5:1, window 1,024", 4, 1024)]:
        n_loc = 24 - n_glob; r = dict(name=name, global_layers=n_glob, local_layers=n_loc, window=window)
        for L in LENS:
            r[f"global_mib_{L}"] = round(n_glob * per_layer * L / MiB, 1)
            r[f"local_mib_{L}"] = round(n_loc * per_layer * min(L, window) / MiB, 1)
            r[f"total_mib_{L}"] = round((n_glob * per_layer * L + n_loc * per_layer * min(L, window)) / MiB, 1)
        rows.append(r)
    return rows


def wren8():
    return dict(cache_numbers_per_token_per_layer=2 * 256, fixed_numbers_per_layer=8 * (32 * 32 + 32), ctx=256,
                cache_numbers_at_256_per_layer=2 * 256 * 256)


def granite():
    kv = 2 * 4 * 4 * 64 * 2                                  # bytes per token, 4 attention blocks
    state = 28 * (48 * 32 * 128 + 3 * (1536 + 2 * 128)) * 2  # bytes, 28 Mamba-2 blocks, any length
    full = 2 * 32 * 4 * 64 * 2                               # if all 32 blocks were attention
    return dict(kv_bytes_per_token=kv, state_bytes=state, state_mib=round(state / MiB, 2), all_attention_kv_bytes_per_token=full,
                equal_at_tokens=round(state / kv), **{f"kv_mib_{L}": round(kv * L / MiB, 1) for L in LENS},
                **{f"all_attention_mib_{L}": round(full * L / MiB, 1) for L in LENS})


def published():
    out = []
    for name, n_attn, n_all, kvh, hd in [("Qwen3-Next-80B-A3B", 12, 48, 2, 256), ("MiniMax-Text-01", 10, 80, 8, 128)]:
        per = 2 * kvh * hd * 2
        out.append(dict(name=name, attention_layers=n_attn, layers=n_all, kv_bytes_per_token=n_attn * per, all_attention_bytes_per_token=n_all * per,
                        **{f"kv_gib_{L}": round(n_attn * per * L / 2**30, 2) for L in LENS + [1048576]},
                        **{f"all_gib_{L}": round(n_all * per * L / 2**30, 2) for L in LENS + [1048576]}))
    return out


if __name__ == "__main__":
    os.makedirs(os.path.join(H, "out"), exist_ok=True)
    d = dict(guest=guest(), local_global=local_global(), wren8=wren8(), granite=granite(), published=published())
    json.dump(d, open(os.path.join(H, "out/cache_math.json"), "w"), indent=1)
    print(json.dumps(d, indent=1))
