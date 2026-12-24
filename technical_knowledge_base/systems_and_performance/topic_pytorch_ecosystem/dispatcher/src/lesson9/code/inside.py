from stops import stops
import torch

a, b = torch.ones(2), torch.ones(3)            # made outside
with torch.inference_mode():
    i, j = torch.ones(2), torch.ones(3)        # made inside
    print("outside tensors, inside the mode:", stops(lambda: a + b))
print("inside tensors, after the mode:  ", stops(lambda: i + j))
