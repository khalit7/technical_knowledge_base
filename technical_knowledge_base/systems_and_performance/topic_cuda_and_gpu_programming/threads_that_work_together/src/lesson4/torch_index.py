import torch

text = torch.tensor([3, 1, 3, 3, 0], device="cuda")

count = torch.zeros(4, device="cuda")
count[text] += 1
print(count.tolist())

count = torch.zeros(4, device="cuda")
count.index_add_(0, text, torch.ones(5, device="cuda"))
print(count.tolist())
