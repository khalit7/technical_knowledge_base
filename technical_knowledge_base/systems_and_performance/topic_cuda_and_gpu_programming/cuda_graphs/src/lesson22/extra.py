"""Lesson 22, revision 1: what a price is made of, no warm-up, a freed input, print inside a recording, a second stream that waits, Adam's learning rate, orders for many texts, the order of recording in a shared pool, which outputs collide."""
import gc
from writer import *
now = lambda: time.perf_counter() * 1e6
model = trained(); window = start_window(); write = writer(model, window); first = window.clone()
# ---- without a warm-up: a fresh model whose first call is the recording
cold = make_model(config, 'cuda').eval(); w2 = first.clone(); f2 = writer(cold, w2)
try: g, n = record(f2); w2.copy_(first); g.replay(); a = n.clone(); w2.copy_(first); print('no warm-up | equal to the ordinary way', torch.equal(a, f2()))
except RuntimeError as e: print('no warm-up |', str(e).split('\n')[0])
# ---- the price of a recording
[write() for _ in range(50)]; torch.cuda.synchronize(); keep = []
for k in range(12):
    g = torch.cuda.CUDAGraph(keep_graph=True); c = torch.cuda.graph(g); t0 = now(); c.__enter__(); t1 = now(); new = write(); t2 = now(); c.__exit__(None, None, None); t3 = now(); g.instantiate(); t4 = now(); g.replay(); torch.cuda.synchronize(); t5 = now(); keep.append((g, new))
    if k in (0, 1, 11): print(f'price | graph {k + 1} | before {t1 - t0:.0f} | write() while recording {t2 - t1:.0f} | end {t3 - t2:.0f} | make ready {t4 - t3:.0f} | first start {t5 - t4:.0f}')
# ---- how long does replay() hold the processor?
x = torch.zeros(4096, device='cuda'); one, _ = record(lambda: x.add_(1)); big = torch.randn(4096, 4096, device='cuda'); big @ big; torch.cuda.synchronize()
for name, g in (('one kernel', one), ('the GPT', keep[-1][0])):
    idle, busy = [], []
    for _ in range(51):
        torch.cuda.synchronize(); a = now(); g.replay(); idle.append(now() - a); torch.cuda.synchronize(); y = big @ big; a = now(); g.replay(); busy.append(now() - a)
    print(f'replay | {name} | card idle {statistics.median(idle):.1f} | card busy {statistics.median(busy):.1f}')
torch.cuda.synchronize(); del keep, big, y
# ---- an input that is freed
x = torch.ones(4096, device='cuda'); g, out = record(lambda: x * 2); g.replay(); a = out[5].item(); at = x.data_ptr(); del x; held = []
inside = lambda t: t.data_ptr() <= at + 20 < t.data_ptr() + 16384      # does t cover the old x[5]?
while len(held) < 2000 and (not held or not inside(held[-1])): held.append(torch.full((4096,), 5., device='cuda'))
g.replay(); print('freed input | before', a, '| a new tensor of 5 covers the old x[5]', inside(held[-1]), '| next start', out[5].item()); del held
# ---- a copy from pinned memory on the list, and the memory changed too early
h = torch.full((4096,), 3.).pin_memory(); g, out = record(lambda: h.to('cuda', non_blocking=True) * 2); big = torch.randn(8192, 8192, device='cuda'); big @ big; r = []
for wait in (False, True):
    h.fill_(3.); torch.cuda.synchronize(); y = [big @ big for _ in range(3)]; g.replay(); torch.cuda.synchronize() if wait else None; h.fill_(4.); torch.cuda.synchronize(); r.append(out[5].item())
print('pinned | start with 3, then 4 written at once', r[0], '| after a wait', r[1]); del big, y
# ---- print of a tensor
x = torch.ones(8, device='cuda')
try: record(lambda: print(x)); print('print(tensor) | no error')
except RuntimeError as e: print('print(tensor) |', str(e.__context__ or e).split('\n')[0], '|', str(e).split('\n')[0])
# ---- a second stream
x = torch.zeros(4096, device='cuda'); s = torch.cuda.Stream()


def three():
    main = torch.cuda.current_stream()
    x.add_(1)
    s.wait_stream(main)
    with torch.cuda.stream(s):
        x.add_(10)
    main.wait_stream(s)
    x.add_(100)


g, _ = record(three); torch.cuda.synchronize(); v = [x[5].item()]
for _ in range(3): g.replay(); torch.cuda.synchronize(); v.append(x[5].item())
print('second stream that waits |', *v)


# ---- Adam: three steps of warm-up, recorded, three starts with 0.1, then the rate becomes 0.01 for three more
def adam(capturable, tensor, graphed):
    p = torch.nn.Parameter(torch.ones(8, device='cuda')); o = torch.optim.Adam([p], lr=torch.tensor(.1, device='cuda') if tensor else .1, capturable=capturable); p.grad = torch.ones(8, device='cuda'); [o.step() for _ in range(3)]
    if graphed: g, _ = record(o.step)
    for i in range(6):
        if i == 3:
            if tensor: o.param_groups[0]['lr'].fill_(.01)
            else: o.param_groups[0]['lr'] = .01
        g.replay() if graphed else o.step()
    return round(p[0].item(), 4)


for cap, ten in ((False, False), (True, False), (True, True)):
    try: r = adam(cap, ten, True)
    except RuntimeError as e: r = 'error: ' + str(e.__context__ or e).split('\n')[0][:150]
    print(f'Adam | capturable {cap} | lr {"tensor" if ten else "number"} | graph {r} | ordinary {adam(cap, ten, False)}')
# ---- orders and whole time, 10 rounds
for w in (1, 8, 64, 1024):
    win = start_window(w); f = writer(model, win); [f() for _ in range(30)]; o, t = [], []
    for _ in range(11):
        torch.cuda.synchronize(); a = now(); [f() for _ in range(10)]; b = now(); torch.cuda.synchronize(); o.append((b - a) / 10); t.append((now() - a) / 10)
    print(f'ten rounds | {w} texts | orders {statistics.median(o):.0f} | all {statistics.median(t):.0f}')


# ---- the order of recording in one pool, and which outputs collide
def best(win):
    with torch.no_grad(): return model(win)[0][:, -1].argmax(-1)


for sizes in ((32, 16, 8, 4, 2, 1), (1, 2, 4, 8, 16, 32)):
    torch.cuda.empty_cache(); pool = torch.cuda.graph_pool_handle(); G = {}; r = 0
    for w in sizes: win = start_window(w); best(win); torch.cuda.empty_cache(); m = torch.cuda.memory_reserved(); G[w] = (*record(lambda: best(win), pool), win); torch.cuda.empty_cache(); r += torch.cuda.memory_reserved() - m
    bad = []
    for a in G:
        for b in G:
            if a != b: G[a][0].replay(); k = G[a][1].clone(); G[b][0].replay(); bad += [] if torch.equal(k, G[a][1]) else [f'{b} over {a}']
    print(f'one pool | {sizes[0]} first | {r} bytes | collide: {", ".join(bad)}'); del G
