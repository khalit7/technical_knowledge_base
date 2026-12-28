"""The names of the generated kernel for one place: row 69, column 3 of shares.py (only for measuring)."""
import math
import torch
from shares import later
torch.manual_seed(0); s = torch.randn(32768, 64, 64, device='cuda').view(-1, 64)[69]; m = later[69 % 64]
fit = s * 0.125; t5 = fit.masked_fill(m, -math.inf); t10 = t5.max(); t12 = (t5 - t10).exp(); t15 = t12.sum(); c = 3
print(f'tmp0 {bool(m[c])} | tmp1 {s[c].item():.3f} | tmp3 {fit[c].item():.3f} | tmp5 {t5[c].item():.3f} | tmp10 {t10.item():.3f} | tmp11 {(t5 - t10)[c].item():.3f} | tmp12 {t12[c].item():.3f} | tmp15 {t15.item():.3f} | tmp18 {(t12 / t15)[c].item():.3f}')
