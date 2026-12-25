import math
import torch
import torch.nn.functional as F

torch.manual_seed(0)
q, k, v = torch.randn(3, 8, 4, 64, 32)  # 8 windows, 4 heads, 64 places
later = torch.ones(64, 64, dtype=torch.bool).triu(1)

fits = q @ k.transpose(2, 3) / math.sqrt(32)
fits = fits.masked_fill(later, float("-inf"))
shares = fits.softmax(dim=-1)
by_hand = shares @ v

in_one = F.scaled_dot_product_attention(q, k, v, is_causal=True)

print("shares    ", tuple(shares.shape), shares.numel(), "numbers")
print("result    ", tuple(in_one.shape), in_one.numel(), "numbers")
print("difference", (by_hand - in_one).abs().max().item())
