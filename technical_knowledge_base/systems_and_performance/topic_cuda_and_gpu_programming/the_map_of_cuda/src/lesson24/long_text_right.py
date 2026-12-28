# the same attention without its table
import torch, torch.nn.functional as F

heads, width = 16, 64
for places in (4096, 32768):
    q = torch.randn(1, heads, places, width, device="cuda")
    k = torch.randn(1, heads, places, width, device="cuda")
    v = torch.randn(1, heads, places, width, device="cuda")
    torch.cuda.reset_peak_memory_stats()
    before = torch.cuda.memory_allocated()
    y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
    y[0, 0, 0, 0].item()
    print(places, "places: done,", round((torch.cuda.max_memory_allocated() - before) / 1e6), "MB of new memory")
    del y
