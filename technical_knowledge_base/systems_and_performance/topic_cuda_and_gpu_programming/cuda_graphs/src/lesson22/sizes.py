"""Lesson 22, sections 3, 7 and 8: what recording costs, one graph for each number of windows, their memory, and larger batches."""
from writer import *
model = trained()
for w in (1, 1, 8, 8):
    window = start_window(w); write = writer(model, window); [write() for _ in range(20)]; torch.cuda.synchronize(); t = time.perf_counter(); graph, new = record(write); torch.cuda.synchronize(); c = (time.perf_counter() - t) * 1e6; f = []
    for _ in range(4): t = time.perf_counter(); graph.replay(); torch.cuda.synchronize(); f.append((time.perf_counter() - t) * 1e6)
    print(f'price | {w} windows | recorded and made ready {c:.0f} | starts ' + ' '.join(f'{q:.0f}' for q in f))
for w in (1, 2, 4, 5, 8, 16, 32, 64, 256, 1024):
    window = start_window(w); write = writer(model, window); a = wall(write); graph, new = record(write); b = wall(graph.replay); print(f'windows {w} | line by line {a:.1f} | graph {b:.1f}'); del graph, new
torch.cuda.empty_cache()
for shared in (False, True):
    pool = torch.cuda.graph_pool_handle() if shared else None; G = []; torch.cuda.synchronize(); torch.cuda.empty_cache()
    for w in (32, 16, 8, 4, 2, 1):
        window = start_window(w); write = writer(model, window); write(); torch.cuda.empty_cache(); r, u = torch.cuda.memory_reserved(), torch.cuda.mem_get_info()[0]
        G.append((record(write, pool), window)); torch.cuda.empty_cache(); print(f'memory | {"one pool for all" if shared else "a pool for each"} | {w} windows | reserved by PyTorch {torch.cuda.memory_reserved() - r} | taken from the card {u - torch.cuda.mem_get_info()[0]}')
    del G
