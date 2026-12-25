import torch
import torch.nn.functional as F
from seen import kernel  # section 3 shows this file

torch.manual_seed(0)
q, k, v = torch.randn(
    3, 2, 8, 1024, 64, device="cuda", dtype=torch.bfloat16)
rule = torch.ones(
    1024, 1024, dtype=torch.bool, device="cuda").tril()


def with_word():
    return F.scaled_dot_product_attention(q, k, v, is_causal=True)


def with_tensor():
    return F.scaled_dot_product_attention(q, k, v, attn_mask=rule)


print("is_causal=True ", kernel(with_word))
print("attn_mask=rule ", kernel(with_tensor))
gap = (with_word() - with_tensor()).abs().max().item()
print("largest result     ", with_word().abs().max().item())
print("largest difference ", gap)
