"""Lesson 17. A plain Python value that changes between calls: when torch.compile starts again, and when it gives up."""
import torch
from by_hand import SCORES, X

graphs = []


def count(gm, example_inputs):
    graphs.append(gm)
    return gm.forward


def forward(table, x, temperature):
    return torch.softmax(table[x] / temperature, dim=-1)


def rounds(table, x, n):
    p = torch.softmax(table[x], dim=-1)
    for _ in range(n):                    # the loop is unrolled: every n is another graph
        p = p * p
    return p


def calls(fn, values):
    graphs.clear()
    torch._dynamo.reset()
    fast = torch.compile(fn, backend=count)
    for v in values:
        fast(*v)
    return len(graphs)


table, x = torch.tensor(SCORES), torch.tensor(X)
torch._logging.set_logs(recompiles=True)
n = calls(forward, [(table, x, 1.0 + i / 4) for i in range(4)])
torch._logging.set_logs()
print('4 calls, a Python float that changes:', n, 'compilations (from the second one on, the number is an input)')
assert n == 2
n = calls(forward, [(table, x, torch.tensor(1.0 + i / 4)) for i in range(4)])
print('4 calls, the same numbers as tensors:', n, 'compilation')
assert n == 1
n = calls(forward, [(table, x[:, :w], torch.tensor(1.0)) for w in (4, 3, 2, 4)])
print('4 calls, windows of 4, 3, 2 and 4 characters:', n, 'compilations')
assert n == 2
n = calls(rounds, [(table, x, k) for k in range(1, 13)])
print('12 calls, a loop count from 1 to 12:', n, 'compilations; the limit is', torch._dynamo.config.recompile_limit)
assert n == torch._dynamo.config.recompile_limit
