import torch

device = "cuda" if torch.cuda.is_available() else "cpu"
x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])
moved = x.to(device)
print(x.device, moved.device)
print(moved is x)                     # is it the very same tensor?
print(moved.to(device) is moved)      # it is there already
moved += 10                           # change the numbers of moved
print(x)
