import torch
from line import line

def way_back(result):          # the nodes of autograd's graph, last one first
    node = result.grad_fn
    while node is not None:
        print("  ", node.name())
        node = node.next_functions[0][0] if node.next_functions else None

x = torch.tensor([1.0, 2.0, 3.0, 4.0], requires_grad=True)
print("eager:")
way_back(line(x))
print("compiled:")
way_back(torch.compile(line)(x))
