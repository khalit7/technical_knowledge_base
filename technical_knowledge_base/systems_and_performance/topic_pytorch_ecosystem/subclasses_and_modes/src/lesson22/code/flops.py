from torch.utils.flop_counter import FlopCounterMode
from model import GPTConfig, get_batch, make_model

config = GPTConfig()
model = make_model(config)
x, y = get_batch(config, step=0)

with FlopCounterMode(display=False) as going:  # True prints a table
    scores, loss = model(x, y)
with FlopCounterMode(display=False) as coming:
    loss.backward()
for name, counter in (("forward", going), ("way back", coming)):
    print(f"{counter.get_total_flops():13,}  {name}, of these")
    for op, n in counter.get_flop_counts()["Global"].items():
        print(f"{n:13,}    {op}")
