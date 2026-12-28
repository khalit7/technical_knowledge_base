"""Lesson 22, opening and sections 1 and 3: the GPT writes characters, line by line and as a CUDA graph. Where does the time go?"""
import subprocess, threading
from writer import *
from torch.profiler import ProfilerActivity, profile

model = trained(); window = start_window(); write = writer(model, window); first = window.clone()
text = ''.join(decode([write().item()]) for _ in range(120)); print('text |', repr(text)); print('text of the training data that follows |', repr(decode(DATA[64:184])))
window.copy_(first); graph, new = record(write); window.copy_(first); again = ''
for _ in range(120): graph.replay(); again += decode([new.item()])
print('text with the graph equal |', again == text)


def both(fn):
    """in the same rounds: when has the processor given all orders, and when is all work done"""
    for _ in range(50): fn()
    torch.cuda.synchronize(); p, t = [], []
    for _ in range(101): a = time.perf_counter(); fn(); b = time.perf_counter(); torch.cuda.synchronize(); p.append((b - a) * 1e6); t.append((time.perf_counter() - a) * 1e6)
    return statistics.median(p), statistics.median(t)


L, G = both(write), both(graph.replay); print(f'time | line by line {L[1]:.1f} | graph {G[1]:.1f}')
print(f'time with .item() | line by line {wall(lambda: write().item()):.1f} | graph {wall(lambda: (graph.replay(), new.item())):.1f}')


def orders(fn):
    """how long the card needs when all orders stand in the queue before it may begin"""
    big = torch.randn(1024, 1024, device='cuda'); out = torch.empty_like(big); a, b = (torch.cuda.Event(enable_timing=True) for _ in range(2)); c = []
    for _ in range(51):
        for _ in range(60): torch.matmul(big, big, out=out)          # small, so that the numbers of the GPT stay in the L2 cache
        a.record(); fn(); b.record(); assert not a.query(), 'the card had begun before all orders were given'; torch.cuda.synchronize(); c.append(a.elapsed_time(b) * 1e3)
    return statistics.median(c)


for name, fn, p in (('line by line', write, L[0]), ('graph', graph.replay, G[0])): c = orders(fn); print(f'orders | {name} | the processor gives them in {p:.1f} | the card needs, all orders waiting {c:.1f}')

short = window[:, -8:].clone(); small = writer(model, short); p, t = both(small); c = orders(small); print(f'the same kernels on 8 characters in place of 64 | line by line {t:.1f} | the processor gives them in {p:.1f} | the card needs, all orders waiting {c:.1f}')


def smi(fn, seconds=3):
    stop = []; read = []

    def ask():
        time.sleep(1.5); read.append(subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu,power.draw', '--format=csv,noheader', '-i', os.environ['CUDA_VISIBLE_DEVICES']], capture_output=True, text=True).stdout.strip()); stop.append(1)
    t = threading.Thread(target=ask); t.start(); k = 0
    while not stop: fn(); torch.cuda.synchronize(); k += 1
    t.join(); return read[0], k


print('nvidia-smi | line by line', smi(write), '| graph', smi(graph.replay))


# the profiler last: after it has run, everything that follows is slower
def spans(fn):
    """when each kernel ran on the card, in us from the call; the profiler watches and slows the processor"""
    for _ in range(20): fn()
    torch.cuda.synchronize()
    with profile(activities=[ProfilerActivity.CUDA]) as p:
        for _ in range(5): fn(); torch.cuda.synchronize()
    e = sorted((k.time_range.start, k.time_range.end, k.name) for k in p.events() if k.device_type.name == 'CUDA'); kern = [k for k in e if not k[2].startswith(('Memcpy', 'Memset'))]; return e, kern


e, kern = spans(write); n = len(kern) // 5; one = kern[2 * n:3 * n]; t0 = one[0][0]
print(f'kernels | {n} | others {(len(e) - len(kern)) / 5:g} | together us {sum(b - a for a, b, _ in one):.1f} | first to last {one[-1][1] - t0:.1f} | longest {max(b - a for a, b, _ in one):.2f}, shortest {min(b - a for a, b, _ in one):.2f}, median {statistics.median(b - a for a, b, _ in one):.2f}')
print('spans | ' + ' '.join(f'{a - t0:.2f}:{b - t0:.2f}' for a, b, _ in one))
g, gk = spans(graph.replay); m = len(gk) // 5; print(f'kernels in the graph | {m} | names {sorted(set(k[2][:40] for k in g))[:4]}')
if m > 1: one = gk[2 * m:3 * m]; t0 = one[0][0]; print(f'graph | together {sum(b - a for a, b, _ in one):.1f} | first to last {one[-1][1] - t0:.1f}'); print('graph spans | ' + ' '.join(f'{a - t0:.2f}:{b - t0:.2f}' for a, b, _ in one))
