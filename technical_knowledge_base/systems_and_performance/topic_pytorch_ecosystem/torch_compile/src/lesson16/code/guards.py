import torch

readings = 0

def count(graph, inputs):      # called once for each reading
    global readings
    readings += 1
    return graph

@torch.compile(backend=count)
def scale(x, factor, twice):
    if twice:
        factor = 2 * factor
    return x * factor

four, six = torch.arange(1.0, 5.0), torch.arange(1.0, 7.0)

for what, x, twice in [
    ("4 numbers", four, False),
    ("4 other numbers", four + 4, False),
    ("6 numbers", six, False),
    ("4 numbers, float64", four.double(), False),
    ("4 numbers, twice", four, True),
    ("4 numbers", four, False),
]:
    before = readings
    result = scale(x, 3, twice)
    print(f"{what:19}", "read again " if readings > before else "guards pass", result.tolist())
