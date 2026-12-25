import torch

happened = ""

def count(graph, inputs):              # called once for each reading
    global happened
    happened = "R"                     # R: read again
    def run(*args):                    # called when its result is used
        global happened
        happened = happened or "="     # =: a kept version ran
        return graph(*args)
    return run

def follow(function, values):
    global happened
    fast = torch.compile(function, backend=count)
    line = ""
    for value in values:
        happened = ""
        fast(value)
        line += (happened or "-") + " "    # -: neither, so ordinary Python
    return line

table = torch.tensor([[0.0, 1.8, 1.1], [0.7, 0.0, 0.7], [1.1, 1.4, 0.0]])

def batch(size):                       # size places, all with the character e
    return torch.zeros(size, dtype=torch.long)

def look_up(x):
    return torch.softmax(table[x], dim=-1)

def cooler(temperature):
    return torch.softmax(table / temperature, dim=-1)

def sharper(times):
    p = torch.softmax(table, dim=-1)
    for _ in range(times):
        p = p * p
    return p

class Counting(torch.nn.Module):
    steps = 0
    def forward(self, x):
        self.steps += 1
        return torch.softmax(table[x], dim=-1)

print("batch, short at the end:", follow(look_up, map(batch, [8, 8, 8, 5] * 3)))
print("temperature, a float:   ", follow(cooler, [1 + i / 4 for i in range(12)]))
print("rounds of a loop:       ", follow(sharper, range(1, 13)))
print("a counter in the model: ", follow(Counting(), [batch(8)] * 12))
