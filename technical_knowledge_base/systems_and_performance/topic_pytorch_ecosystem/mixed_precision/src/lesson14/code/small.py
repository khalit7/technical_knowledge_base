import torch

right = torch.tensor(0.000000024)      # one slope, float32
for scale in (1, 1024):
    kept = (right * scale).to(torch.float16)
    back = kept.float() / scale
    print(f"times {scale:4}: float16 holds {kept.item():.12f},",
          f"that is {back.item():.12f}")
