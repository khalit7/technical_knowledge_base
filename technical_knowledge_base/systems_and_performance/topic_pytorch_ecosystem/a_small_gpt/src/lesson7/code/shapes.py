import torch
import torch.nn as nn
import torch.nn.functional as F

B, T, C, H = 2, 10, 256, 4                 # 4 heads
x = torch.randn(B, T, C)
qkv = nn.Linear(C, 3 * C)
proj = nn.Linear(C, C)

a = qkv(x)
print("qkv(x)      ", tuple(a.shape))
q, k, v = a.split(C, dim=2)
print("q           ", tuple(q.shape))
q = q.view(B, T, H, C // H)
print("view        ", tuple(q.shape))
q = q.transpose(1, 2)
print("transpose   ", tuple(q.shape))
k = k.view(B, T, H, C // H).transpose(1, 2)
v = v.view(B, T, H, C // H).transpose(1, 2)
y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
print("attention   ", tuple(y.shape))
y = y.transpose(1, 2)
print("transpose   ", tuple(y.shape))
y = y.reshape(B, T, C)
print("reshape     ", tuple(y.shape))
print("proj(y)     ", tuple(proj(y).shape))
