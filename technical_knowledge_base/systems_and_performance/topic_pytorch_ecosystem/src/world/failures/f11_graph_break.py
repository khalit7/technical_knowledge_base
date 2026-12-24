"""Lesson 17. A print of a tensor's value inside the model: torch.compile must cut the graph in two."""
import torch
from by_hand import SCORES, X

graphs = []


def count(gm, example_inputs):            # a backend that compiles nothing and counts the graphs it is given
    graphs.append(gm)
    return gm.forward


def forward(table, x, chatty):
    scores = table[x]
    if chatty:
        print('   largest score', round(scores.max().item(), 4))
    return torch.softmax(scores, dim=-1)


table, x = torch.tensor(SCORES), torch.tensor(X)
for chatty in (False, True):
    graphs.clear()
    torch._dynamo.reset()
    torch.compile(forward, backend=count)(table, x, chatty)
    assert len(graphs) == 1 + chatty
    print('with the print:' if chatty else 'without it:', len(graphs), 'graph' + 's' * (len(graphs) > 1))
report = torch._dynamo.explain(forward)(table, x, True)
print('graph breaks:', report.graph_break_count)
print(str(report.break_reasons[0].reason))
try:
    torch.compile(forward, backend=count, fullgraph=True)(table, x, True)
except Exception as e:
    print('with fullgraph=True:', type(e).__name__ + ':', e)
