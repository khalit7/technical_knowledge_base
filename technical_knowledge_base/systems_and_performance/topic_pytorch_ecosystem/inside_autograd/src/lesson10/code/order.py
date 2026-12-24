import torch

score = torch.tensor(6.).log()
score.requires_grad = True
part = score.exp()
total = part + 4
prob = part / total
loss = -prob.log()

nodes = []
def collect(node):
    if node is not None and node not in nodes:
        nodes.append(node)
        for earlier, _ in node.next_functions:
            collect(earlier)

def tell(node):
    return lambda slopes: print(node.name(), f"{slopes[0].item():.4f}")

collect(loss.grad_fn)
for node in nodes:
    node.register_prehook(tell(node))   # called just before it runs
loss.backward()
