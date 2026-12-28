import torch
import torch.nn.functional as F

torch.manual_seed(0)
places = 4096
q, k, v = torch.randn(3, places, 64)               # one head, on the processor
query = torch.arange(places)[:, None]

most = torch.full((places, 1), -torch.inf)         # for each query: the largest score so far,
total = torch.zeros(places, 1)                     # the sum,
mix = torch.zeros(places, 64)                      # and the result, not yet divided
for t in range(0, places, 64):                     # 64 keys at a time
    s = q @ k[t:t + 64].T / 8                      # scores of this piece
    s[query < torch.arange(t, t + 64)] = -torch.inf    # hide the keys that come later
    now = torch.maximum(most, s.max(1, keepdim=True).values)
    factor = torch.exp(most - now)                 # correct what is already added
    w = torch.exp(s - now)                         # weights of this piece
    total = total * factor + w.sum(1, keepdim=True)
    mix = mix * factor + w @ v[t:t + 64]
    most = now
out = mix / total                                  # divide once, at the end

right = F.scaled_dot_product_attention(q[None], k[None], v[None], is_causal=True)[0]
print("largest difference", (out - right).abs().max().item())
print("scores held at once", s.numel(), "of", places * places)
