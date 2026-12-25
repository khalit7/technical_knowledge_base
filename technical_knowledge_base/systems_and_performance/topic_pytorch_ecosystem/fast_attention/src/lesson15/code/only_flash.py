import torch
import torch.nn.functional as F
from torch.nn.attention import SDPBackend, sdpa_kernel

q, k, v = torch.randn(
    3, 2, 8, 1024, 64, device="cuda", dtype=torch.bfloat16)
rule = torch.ones(
    1024, 1024, dtype=torch.bool, device="cuda").tril()

with sdpa_kernel(SDPBackend.FLASH_ATTENTION):
    F.scaled_dot_product_attention(q, k, v, is_causal=True)
    print("is_causal=True: ran")
    F.scaled_dot_product_attention(q, k, v, attn_mask=rule)
