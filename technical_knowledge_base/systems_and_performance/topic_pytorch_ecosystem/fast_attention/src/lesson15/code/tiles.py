import torch
from torch.nn.attention.flex_attention import create_block_mask

text = torch.tensor([0] * 10 + [1] * 6)  # each place: its text


def rule(b, h, q_place, k_place):
    return (text[q_place] == text[k_place]) & (q_place >= k_place)


place = torch.arange(16)
for row in rule(None, None, place[:, None], place):
    print("".join("x" if seen else "." for seen in row))

blocks = create_block_mask(
    rule, None, None, 16, 16, device="cpu", BLOCK_SIZE=4)
print("mixed", blocks.kv_num_blocks.tolist())
print("full ", blocks.full_kv_num_blocks.tolist())
