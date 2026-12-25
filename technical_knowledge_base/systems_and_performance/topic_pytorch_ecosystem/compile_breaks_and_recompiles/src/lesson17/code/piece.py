import torch

def show(graph, inputs):       # gets each compiled graph
    print("    --- a compiled graph")
    for line in graph.code.strip().split("\n")[1:]:
        print(line)
    return graph

@torch.compile(backend=show)
def scale(x):
    largest = x.max().item()   # the cut
    return x / largest         # the second piece

for value in (2.0, 4.0, 8.0, 16.0):
    print("largest number:", value)
    scale(torch.tensor([1.0, value]))
