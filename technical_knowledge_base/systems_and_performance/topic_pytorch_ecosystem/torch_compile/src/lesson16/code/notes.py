import torch
from line import line

def show(graph, inputs):
    for node in graph.graph.nodes:
        if "example_value" in node.meta:
            print(node.name, node.meta["example_value"])
    return graph

fast = torch.compile(line, backend=show)
fast(torch.tensor([1.0, 2.0, 3.0, 4.0]))
