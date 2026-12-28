# attention by hand, on a long text
import torch

heads, width = 16, 64
for places in (4096, 32768):
    q = torch.randn(1, heads, places, width, device="cuda")
    k = torch.randn(1, heads, places, width, device="cuda")
    v = torch.randn(1, heads, places, width, device="cuda")
    scores = q @ k.transpose(-1, -2) / 8
    hide = torch.ones(places, places, dtype=torch.bool, device="cuda").triu(1)
    y = scores.masked_fill(hide, float("-inf")).softmax(-1) @ v
    print(places, "places: done")
    del scores, hide, y
