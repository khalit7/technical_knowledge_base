import torch
from counter import Multiplications
from model import GPTConfig, get_batch, make_model

with Multiplications() as one:
    torch.nn.Linear(4, 2)(torch.ones(1, 4))
print("one small layer:", one.total)

config = GPTConfig()
model = make_model(config)
x, y = get_batch(config, step=0)
with Multiplications() as count:
    model(x, y)
print(f"small GPT, forward: {count.total:,}")
print("not counted:", len(count.unknown), "operators, among them")
for name in sorted(count.unknown):
    if "attention" in name or "gelu" in name:
        print(" ", name)
