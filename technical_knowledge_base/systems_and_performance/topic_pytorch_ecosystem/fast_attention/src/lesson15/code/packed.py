import torch
from torch.nn.attention.flex_attention import (
    create_block_mask, flex_attention)
from torch.nn.functional import scaled_dot_product_attention

attend = torch.compile(flex_attention)
make_blocks = torch.compile(create_block_mask)


def number_texts(starts):  # one higher from each place where a text begins
    text = torch.zeros(2, 4096, dtype=torch.long, device="cuda")
    for window, places in enumerate(starts):
        for place in places:
            text[window, place:] += 1
    return text


def rule(b, h, q_place, k_place):
    same_text = text[b, q_place] == text[b, k_place]
    return same_text & (q_place >= k_place)


def gap(out):  # only a test: the same rule as a mask tensor
    window = torch.arange(2, device="cuda")[:, None, None, None]
    place = torch.arange(4096, device="cuda")
    table = rule(window, None, place[:, None], place)
    by_table = scaled_dot_product_attention(q, k, v, attn_mask=table)
    return (out - by_table).abs().max().item()


torch.manual_seed(0)
q, k, v = torch.randn(
    3, 2, 8, 4096, 64, device="cuda", dtype=torch.bfloat16)

text = number_texts([[900, 2400, 2800], [2100, 2800]])
blocks = make_blocks(rule, 2, None, 4096, 4096)
out = attend(q, k, v, block_mask=blocks)  # the line for your model
print("mixed, full", blocks.kv_num_blocks.sum().item(),
      blocks.full_kv_num_blocks.sum().item(), "of", 2 * 32 * 32)
print("gap            ", gap(out))

text = number_texts([[1100, 2096, 2796], [500, 2200]])  # the next batch
print("old block mask ", gap(attend(q, k, v, block_mask=blocks)))
blocks = make_blocks(rule, 2, None, 4096, 4096)
print("new block mask ", gap(attend(q, k, v, block_mask=blocks)))
