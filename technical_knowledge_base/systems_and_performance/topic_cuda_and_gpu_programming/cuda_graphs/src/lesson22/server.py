import torch
from model import DATA, GPTConfig, get_batch, make_model, make_optimizer, train_step

config = GPTConfig()
model = make_model(config, "cuda")
opt = make_optimizer(model)
for i in range(1000):
    x, y = get_batch(config, i, "cuda")
    train_step(model, opt, x, y)
model.eval()

@torch.no_grad()
def best_next(window):                        # one character for each row
    return model(window)[0][:, -1].argmax(-1)

graphs = {}
side = torch.cuda.Stream()
pool = torch.cuda.graph_pool_handle()         # one memory pool for all graphs
for size in (32, 16, 8, 4, 2, 1):             # the largest first
    window = torch.zeros(size, 64, dtype=torch.long, device="cuda")
    torch.cuda.synchronize()
    with torch.cuda.stream(side):             # warm up
        best_next(window)
    torch.cuda.synchronize()
    graph = torch.cuda.CUDAGraph()
    with torch.cuda.graph(graph, pool=pool):
        new = best_next(window)
    graphs[size] = (graph, window, new)

def next_characters(texts):                   # one row of 64 characters for each text
    k = len(texts)
    size = min(s for s in graphs if s >= k)   # the smallest graph with room for k
    graph, window, new = graphs[size]
    window[:k].copy_(texts)                   # into the recorded place
    graph.replay()
    return new[:k].clone()                    # copy before the next start

def some_texts(k, first):
    return torch.stack([DATA[first + 9 * i : first + 9 * i + 64] for i in range(k)]).to("cuda")

wrong = 0
for k in range(1, 33):
    texts = some_texts(k, 3 * k)
    if not torch.equal(next_characters(texts), best_next(texts)):
        wrong += 1
print("wrong batches of 32:", wrong)

for first, second in ((2, 4), (4, 2)):
    graph, window, new = graphs[first]
    window.copy_(some_texts(first, 0))
    graph.replay()
    print(f"output of the graph for {first}:", new.tolist())
    next_characters(some_texts(second, 500))
    print(f"  after a start of the graph for {second}:", new.tolist())
