from stops import stops
import torch

a, b = torch.ones(2), torch.ones(3)            # 2 and 3 do not fit
w = torch.ones(2, requires_grad=True)          # marked

print("\n".join(stops(lambda: w + b)))
print("a + b takes the same route:", stops(lambda: a + b) == stops(lambda: w + b))
with torch.no_grad():
    print("w + b under no_grad too:   ", stops(lambda: w + b) == stops(lambda: a + b))
