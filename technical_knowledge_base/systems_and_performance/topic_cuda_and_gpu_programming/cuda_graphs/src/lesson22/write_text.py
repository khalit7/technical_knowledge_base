import torch
from model import DATA, GPTConfig, decode, get_batch, make_model, make_optimizer, train_step

config = GPTConfig()
model = make_model(config, "cuda")
opt = make_optimizer(model)
for i in range(1000):                    # train it on the course's short text
    x, y = get_batch(config, i, "cuda")
    train_step(model, opt, x, y)
model.eval()

start = DATA[:64].view(1, 64).to("cuda")
window = start.clone()                   # the 64 characters that the model reads

@torch.no_grad()
def write():                             # writes one character
    scores = model(window)[0][:, -1]     # 43 scores for the next one
    new = scores.argmax(-1, keepdim=True)
    window.copy_(torch.cat([window[:, 1:], new], 1))
    return new

side = torch.cuda.Stream()
torch.cuda.synchronize()                 # wait until the card has done all
with torch.cuda.stream(side):            # warm up in a side stream
    for _ in range(3):
        write()
torch.cuda.synchronize()
window.copy_(start)

graph = torch.cuda.CUDAGraph()
with torch.cuda.graph(graph):            # record: nothing runs
    new = write()

ids = []
for _ in range(40):
    graph.replay()                       # one start: all kernels of write()
    ids.append(new.item())
print("read at once: ", decode(ids))

window.copy_(start)
kept = []
for _ in range(40):
    graph.replay()
    kept.append(new)
print("kept as new:  ", decode(kept))

window.copy_(start)
kept = []
for _ in range(40):
    graph.replay()
    kept.append(new.clone())
print("kept as clone:", decode(kept))

for first in (0, 300, 600):              # three different texts
    text = DATA[first:first + 64].view(1, 64)
    window.copy_(text)
    right = write().clone()              # the ordinary way
    window.copy_(text)
    graph.replay()                       # the graph
    print("equal:", torch.equal(new, right))
