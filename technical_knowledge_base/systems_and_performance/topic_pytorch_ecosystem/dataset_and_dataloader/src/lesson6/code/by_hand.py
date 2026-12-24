import torch
from windows import data

torch.manual_seed(0)
order = torch.randperm(len(data)).tolist()     # 0 to 4, shuffled
print("order", order)
for start in range(0, len(data), 2):
    numbers = order[start : start + 2]         # 1 which ones?
    items = [data[i] for i in numbers]         # 2 fetch them
    x = torch.stack([item[0] for item in items])
    y = torch.stack([item[1] for item in items])  # 3 one batch
    print(numbers, x.tolist(), tuple(x.shape))    # 4 hand it over
