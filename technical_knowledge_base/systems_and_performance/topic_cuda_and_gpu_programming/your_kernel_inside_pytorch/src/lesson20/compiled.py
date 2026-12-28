import torch
import mine
from page import batch, loss_of
from small import small_gpt, with_our_softmax

model = small_gpt(with_our_softmax)
x, y = [t.cuda() for t in batch(0)]
parts = []


def count(part, inputs):                 # stands in for the compiler
    parts.append([n for n in part.graph.nodes if "mine" in str(n.target)])
    return part                           # runs it unchanged


loss = loss_of(torch.compile(model, backend=count), x, y)
print("parts of the model:", len(parts), " calls of our softmax:", len(parts[0]))
loss = loss_of(model, x, y)
loss.backward()
slope = model.tok.weight.grad.clone()
model.zero_grad()

fast = torch.compile(model)               # the real compiler
loss2 = loss_of(fast, x, y)
loss2.backward()
print("loss", round(loss.item(), 4), "compiled", round(loss2.item(), 4))
print("slopes differ by at most", f"{(model.tok.weight.grad - slope).abs().max():.0e}")
