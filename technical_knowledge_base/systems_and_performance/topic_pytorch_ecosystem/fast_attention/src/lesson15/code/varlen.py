import torch
from torch.nn.attention.varlen import varlen_attn

# as in lesson 7 before the heads: windows, places, 8 heads x 64
q, k, v = torch.randn(
    3, 2, 4096, 512, device="cuda", dtype=torch.bfloat16)
q, k, v = [x.reshape(2 * 4096, 8, 64) for x in (q, k, v)]
starts = torch.tensor(  # where each text begins, and the end
    [0, 900, 2400, 2800, 4096, 6196, 6896, 8192],
    dtype=torch.int32, device="cuda")
longest = 2100  # places in the longest text
out = varlen_attn(q, k, v, starts, starts, longest, longest,
                  window_size=(-1, 0))  # only earlier places
print(out.shape)
