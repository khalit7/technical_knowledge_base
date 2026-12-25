import torch
import torch.nn.functional as F

torch.manual_seed(0)
q, k, v = torch.randn(3, 2, 8, 1000, 64)        # two windows
length = torch.tensor([1000, 600])  # real places in each

place = torch.arange(1000)
real = place < length[:, None]                  # (2, 1000)
causal = place[:, None] >= place                # (1000, 1000)
rule = causal & real[:, None, None, :]  # (2, 1, 1000, 1000)

masked = F.scaled_dot_product_attention(q, k, v, attn_mask=rule)
plain = F.scaled_dot_product_attention(q, k, v, is_causal=True)
gap = (masked - plain).abs().amax(dim=(1, 3))   # (2, 1000)
print("bytes of the mask         ", rule.numel())
print("largest gap, real places  ", gap[real].max().item())
print("largest gap, filled places", gap[~real].max().item())
