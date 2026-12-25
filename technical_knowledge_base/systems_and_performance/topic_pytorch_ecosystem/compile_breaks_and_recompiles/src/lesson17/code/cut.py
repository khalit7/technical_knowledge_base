import torch

def show(graph, inputs):       # gets each compiled graph
    print("--- a compiled graph")
    print(graph.code.strip())
    print("---")
    return graph

@torch.compile(backend=show)
def guess(table, x):
    scores = table[x]
    print("largest score:", scores.max().item())
    return torch.softmax(scores, dim=-1)

table = torch.tensor([[0.0, 1.8, 1.1], [0.7, 0.0, 0.7], [1.1, 1.4, 0.0]])
x = torch.tensor([2, 0, 0, 1])                      # s, e, e, h

print("CALL 1")
guess(table, x)
print("CALL 2")
guess(table, x)
