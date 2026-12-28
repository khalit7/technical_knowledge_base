"""Lesson 22, sections 4, 5 and 6: what a graph made by hand in PyTorch keeps, leaves out and overwrites."""
from writer import *
model = trained(); window = start_window(); first = window.clone(); write = writer(model, window)
right = ''.join(decode([write().item()]) for _ in range(40))
window.copy_(first); write(); graph, new = record(write)
print('== kept')
window.copy_(first); kept, copies = [], []
for _ in range(40): graph.replay(); kept.append(new); copies.append(new.clone())
print('kept.append(new)         |', repr(decode(kept))); print('kept.append(new.clone()) |', repr(decode(copies))); print('right                    |', repr(right))
print('one place |', len({k.data_ptr() for k in kept}), 'different addresses in kept,', len({k.data_ptr() for k in copies}), 'in copies')
print('== a print and a counter'); calls = 0


def talk():
    global calls; calls += 1; print('writing a character'); return write()


g, n = record(talk)
for _ in range(3): g.replay()
torch.cuda.synchronize(); print('starts 3, calls', calls)
print('== item')
try: record(lambda: write().item()); print('no error')
except RuntimeError as e: print('at .item():', str(e.__context__).split('\n')[0]); print('at the end of the recording:', str(e).split('\n')[0])
print('== an order in the default stream inside'); x = torch.zeros(4096, device='cuda'); main = torch.cuda.default_stream()


def three():
    x.add_(1)
    with torch.cuda.stream(main): x.add_(10)
    x.add_(100)


g, _ = record(three); torch.cuda.synchronize(); print('after recording', x[5].item())
for k in range(3): g.replay(); torch.cuda.synchronize(); print('after start', k + 1, x[5].item())
print('== an if'); x = torch.ones(4096, device='cuda'); y = torch.zeros(4096, device='cuda'); up = True


def branch(): y.copy_(x * 2 if up else x * 100)


g, _ = record(branch); g.replay(); a = y[0].item(); up = False; g.replay(); print('up', a, 'down', y[0].item())
print('== a new tensor'); g, out = record(lambda: x * 2); x = torch.full((4096,), 5., device='cuda'); g.replay(); print('x is now 5, the graph says', out[0].item())
print('== a tensor from the processor inside'); h = torch.full((4096,), 3.)
for name, src in (('ordinary', h), ('pinned', h.pin_memory())):
    src.fill_(3.)
    try: g, out = record(lambda: src.to('cuda', non_blocking=True) * 2); g.replay(); torch.cuda.synchronize(); a = out[0].item(); src.fill_(4.); g.replay(); torch.cuda.synchronize(); print(name, 'recorded with 3:', a, 'then 4:', out[0].item())
    except RuntimeError as e: print(name, str(e).split('\n')[0])
