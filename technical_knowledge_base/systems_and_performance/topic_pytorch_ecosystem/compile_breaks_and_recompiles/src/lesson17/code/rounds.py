import torch

readings = 0
def counted(graph, inputs):            # stands where the compiler would be
    global readings
    readings += 1
    return graph

@torch.compile(backend=counted)
def double(x, n):                      # n is a tensor
    for k in range(12):                # always 12 rounds
        x = torch.where(k < n, x * 2, x)
    return x

for n in range(1, 13):
    x = double(torch.ones(1), torch.tensor(n))
    print(int(x), end=" ")
print("\nreadings:", readings)
