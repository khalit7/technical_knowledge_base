import torch

device = "cuda"
a = torch.randn(8192, 8192, device=device)
table = torch.zeros(43, 32, device=device)     # rows 0 to 42

for numbers in ([7, 42], [7, 43]):             # two steps
    x = torch.tensor(numbers, device=device)
    b = a @ a                                  # keeps the card busy
    rows = table[x]                            # there is no row 43
    total = rows.sum()
    twice = total * 2
    print("three lines later")
    print(twice.item())
