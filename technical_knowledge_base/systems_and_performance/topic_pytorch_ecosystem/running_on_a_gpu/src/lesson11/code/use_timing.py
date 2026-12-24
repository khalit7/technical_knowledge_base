import torch
from timing import time_ms

device = "cuda" if torch.cuda.is_available() else "cpu"
for n in (2048, 4096):
    a = torch.randn(n, n, device=device)
    median, low, high = time_ms(lambda: a @ a)
    print(f"{n}: {median:.2f} ms, from {low:.2f} to {high:.2f}")
