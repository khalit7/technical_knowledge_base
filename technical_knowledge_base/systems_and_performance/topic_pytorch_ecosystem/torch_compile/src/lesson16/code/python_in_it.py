import torch

readings = calls = 0

def count(graph, inputs):      # called once for each list
    global readings
    readings += 1
    return graph

def with_print(x):
    a = x * 3
    print("*", end=" ")
    return a + 1

def with_counter(x):
    global calls
    calls += 1
    return x * 3

class Counting(torch.nn.Module):
    k = 0
    def forward(self, x):
        self.k += 1            # changes the module itself
        return x * 3

module = Counting()
for name, f in [("print", with_print), ("a global counter", with_counter), ("self.k += 1", module)]:
    fast, readings, seen = torch.compile(f, backend=count), 0, []
    for call in range(10):
        fast(torch.ones(4))
        seen.append(readings)
    print(f"{name}: lists after each call:", *seen)
print("the global counter:", calls, " self.k:", module.k)
