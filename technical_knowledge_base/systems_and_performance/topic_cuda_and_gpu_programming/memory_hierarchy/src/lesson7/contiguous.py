import math, torch, torch.nn.functional as F
from torch.profiler import profile, ProfilerActivity

windows, length, heads, width = 8, 64, 4, 64                    # one batch of the small GPT
q, k, v = torch.randn(3, windows, heads, length, width, device="cuda")
hide = torch.ones(length, length, dtype=torch.bool, device="cuda").triu(1)

def by_hand():                                                  # softmax(q @ k) @ v, written out
    scores = q @ k.transpose(-2, -1) / math.sqrt(width)
    return scores.masked_fill(hide, -math.inf).softmax(-1) @ v

def pytorch():
    return F.scaled_dot_product_attention(q, k, v, is_causal=True)

for attention in by_hand, pytorch:
    result = attention()                                        # (8, 4, 64, 64): window, head, character, number
    y = result.transpose(1, 2)                                  # (8, 64, 4, 64): window, character, head, number
    with profile(activities=[ProfilerActivity.CUDA]) as p:
        z = y.contiguous()
        torch.cuda.synchronize()
    kernels = [e.name for e in p.events() if "kernel" in e.name]
    print(attention.__name__, "result, strides:", result.stride())
    print("  after transpose:       ", y.stride(), "| kernels launched:", len(kernels), "| same memory:", z.data_ptr() == y.data_ptr())
