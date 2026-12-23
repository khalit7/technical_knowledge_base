"""The closing worked problem: a 128K-context assistant on one 80 GB card (synthesis page, 2026-12-23).

Pure arithmetic with the course's formulas, no run. Budget: 80 GB = 80e9 bytes = 74.5 GiB, of which a reserve is kept for
activations, the runtime and fragmentation (an assumption, stated on the page: 10%). Every candidate keeps Llama 3.1 8B's
shape (32 layers, width 4,096, 32 query heads of 128, its config.json) and changes ONE thing about what each token keeps;
then two released designs that fit the card as shipped. Output: ../out/design128k.json.
Run: python3 synth/design128k.py
"""
import json, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = {r['name']: r for r in json.load(open(os.path.join(HERE, 'out', 'models6.json')))}
GiB, KiB = 2**30, 1024
T = 131072
CARD = 80e9 / GiB
RESERVE = 0.10
ROOM = CARD * (1 - RESERVE)
L, H, hd = 32, 32, 128
w8 = M['Llama 3.1 8B']['total'] * 2 / GiB          # bf16 weights


def kv_layer(kv_heads):
    return 2 * kv_heads * hd * 2                     # key and value, bf16


cands = []
def add(key, name, lesson, per_token_layers, weights, state=0.0, note=''):
    """per_token_layers: list of (bytes per token, tokens kept at T) per layer"""
    held = sum(b * k for b, k in per_token_layers) / GiB + state
    card = sum(b for b, _ in per_token_layers) / KiB
    room = ROOM - weights
    n = int(room // held) if held > 0 else None
    cands.append(dict(key=key, name=name, lesson=lesson, weights_GiB=round(weights, 2), card_KiB=round(card, 2),
                      held_GiB=round(held, 2), held_exact_GiB=held, state_GiB=round(state, 3), room_GiB=round(room, 2), requests=n,
                      left_GiB=round(room - (n or 0) * held, 3), note=note))

add('mha', 'MHA: a key and value per query head', 6, [(kv_layer(32), T)] * L, w8, note='every head keeps its own')
add('gqa', 'GQA, 8 key-value heads (as released)', 6, [(kv_layer(8), T)] * L, w8)
add('mla', 'MLA: a 512-number latent and a 64-number position key per layer', 6, [((512 + 64) * 2, T)] * L, w8,
    note='DeepSeek-V3 sizes; the up-projections add weights, not counted here')
# Gemma 3's pattern: every 6th layer global, the rest a 1,024-token window
pat = [(kv_layer(8), T) if (i + 1) % 6 == 0 else (kv_layer(8), 1024) for i in range(L)]
add('win', 'GQA-8 with windows: 5 of every 6 layers keep the last 1,024 tokens', 7, pat, w8)
# hybrid 3:1, fixed-size layers sized like Qwen3-Next's Gated DeltaNet (32 value heads of 128 x 128, fp32)
st = (L - L // 4) * 32 * 128 * 128 * 4 / GiB
pat = [(kv_layer(8), T) if (i + 1) % 4 == 0 else (0, 0) for i in range(L)]
add('hyb', 'Hybrid 3:1: one GQA-8 layer in four, the rest fixed-size', 10, pat, w8, state=st,
    note='fixed-size layers sized like Qwen3-Next\'s; their weights are taken as equal to attention\'s')
# released: gpt-oss-120b as shipped, expert matrices in MXFP4 (4 bits + one 8-bit scale per 32 numbers = 4.25 bits), the rest bf16
g = M['gpt-oss-120b']
# only the experts' weight matrices are MXFP4; their biases, the router and everything else stay bf16 (checked: this gives
# 65,248,815,744 bytes, the total_size in the checkpoint's model.safetensors.index.json, fetched 2026-12-23)
wmat = 36 * 128 * (2880 * 2 * 2880 + 2880 * 2880)
wg = (wmat * 4.25 / 8 + (g['total'] - wmat) * 2) / GiB
assert round(wg * GiB) == 65_248_815_744, wg * GiB
pat = [(kv_layer(8) // 2, T if i % 2 else 128) for i in range(36)]   # head_dim 64: 2 KiB per layer; even layers windowed (128)
add('gptoss', 'gpt-oss-120b as released (experts in MXFP4)', 8, pat, wg, note='117B stored, 5.1B active; windows of 128 in half its layers')
# dense model of the same weight bytes, to show what the memory buys
q = M['Qwen3-Next 80B-A3B']
# precision check: the dense 8B stored the gpt-oss way: its feed-forward matrices in MXFP4 (as gpt-oss's experts), and
# attention, norms, embedding and output layer in bf16 (as gpt-oss keeps them; its quantization_config)
ll = M['Llama 3.1 8B']; ffn = ll['parts']['feed-forward (all experts)']
w8q = (ffn * 4.25 / 8 + (ll['total'] - ffn) * 2) / GiB
gqa_held = next(c for c in cands if c['key'] == 'gqa')['held_exact_GiB']; win_held = next(c for c in cands if c['key'] == 'win')['held_exact_GiB']
add('q8', 'Dense 8B stored the gpt-oss way (feed-forward matrices in MXFP4, the rest bf16), GQA-8', 8, [(kv_layer(8), T)] * L, w8q,
    note='bytes like gpt-oss, not quality: gpt-oss was trained for MXFP4')
q8 = dict(weights_GiB=round(w8q, 2), room_GiB=round(ROOM - w8q, 2), gqa_requests=int((ROOM - w8q) // gqa_held), win_requests=int((ROOM - w8q) // win_held))
print('dense 8B, feed-forward matrices in MXFP4 (the gpt-oss way): weights %.2f GiB, room %.2f, GQA %d requests, windows %d' % (w8q, ROOM - w8q, q8['gqa_requests'], q8['win_requests']))
res = dict(llama8b_mxfp4=q8, card_GiB=round(CARD, 2), reserve=RESERVE, room_GiB=round(ROOM, 2), T=T, llama8b_weights_GiB=round(w8, 2),
           gptoss_weights_GiB=round(wg, 2), qnext_weights_bf16_GiB=round(q['total'] * 2 / GiB, 1), cands=cands)
json.dump(res, open(os.path.join(HERE, 'out', 'design128k.json'), 'w'), indent=1)
print('card %.2f GiB, room %.2f GiB; Qwen3-Next bf16 weights %.1f GiB' % (CARD, ROOM, q['total'] * 2 / GiB))
for c in cands:
    print('%-7s weights %6.2f  card %7.2f KiB  held@128K %6.2f GiB (state %.3f)  room %6.2f  requests %s' % (
        c['key'], c['weights_GiB'], c['card_KiB'], c['held_GiB'], c['state_GiB'], c['room_GiB'], c['requests']))
