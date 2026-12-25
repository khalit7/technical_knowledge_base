import torch

def show(graph, inputs):
    print("--- a compiled graph")
    print(graph.code.strip())
    print("---")
    return graph

table = torch.tensor([[0.0, 1.8, 1.1], [0.7, 0.0, 0.7], [1.1, 1.4, 0.0]])

@torch.compile(backend=show)
def cooler(temperature):
    return torch.softmax(table / temperature, dim=-1)

for temperature in (1.0, 1.25, 1.5):
    print("temperature", temperature)
    cooler(temperature)
