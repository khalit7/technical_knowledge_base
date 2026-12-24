import torch
from torch.export import Dim
from trained import apart, model, x

sizes = {0: Dim("texts", min=1, max=64), 1: Dim("places", min=1, max=64)}
program = torch.export.export(model, (x,), dynamic_shapes=(sizes,))
torch.export.save(program, "flexible.pt2")   # overwrites flexible.pt2

run = program.module()
for texts, places in ((8, 64), (3, 20), (1, 1)):
    some = x[:texts, :places]
    print(texts, places, apart(run(some), model(some)))
long = torch.zeros(2, 100, dtype=torch.long)
try:
    run(long)
except AssertionError as e:
    print(e)
