import torch
from line import line

def show(graph, inputs):       # torch.compile hands us what it read
    print("PyTorch has read the function:")
    print(graph.code.strip())
    return graph               # run it as it is, without a compiler

fast = torch.compile(line, backend=show)
x = torch.tensor([1.0, 2.0, 3.0, 4.0])
print("call 1:", fast(x))
print("call 2:", fast(x))
