import torch

for value in (0.000000024, 1.0001, 70000.0):
    print("you write", value)
    for name in ("float32", "bfloat16", "float16"):
        kept = torch.tensor(value, dtype=getattr(torch, name)).item()
        print(f"  {name:9}{kept:.9f}")
