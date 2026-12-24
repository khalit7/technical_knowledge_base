"""Everything that lesson 6 says beside its printed programs: counts on torch 2.16.0, CPU only, never more than 4 processes. Called by measure.py, which passes the folder with book.txt as the current folder.
usage: python -B more.py <name of one check>   prints one JSON value"""
import json, os, random, sys, time, warnings
os.environ.setdefault('CUDA_VISIBLE_DEVICES', '')
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/code']
import numpy as np, torch
from torch.utils.data import DataLoader, Dataset, IterableDataset, RandomSampler, get_worker_info
from windows import Windows
from pages import Pages, count
torch.set_num_threads(1)
text = open('book.txt', encoding='ascii').read(); chars = sorted(set(text)); ids = torch.tensor([chars.index(c) for c in text]); train_ids = ids[:len(ids) * 9 // 10]


def error(f):
    try: return {'value': str(f())}
    except Exception as e: return {'error': type(e).__name__ + ': ' + str(e).strip()}


def warning(f):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always'); f(); return [str(x.message) for x in w]


class Uneven(Pages):
    """Page 8 x 25 x k comes from a file that takes 0.4 s; the others are quick (3 ms)."""
    def __getitem__(self, i):
        time.sleep(.4 if i % 200 == 40 else .003); self.made[i] = 1; return self.ids[i]


def uneven():
    out = {}
    for factor in (1, 2, 6):
        data = Uneven(); it = iter(DataLoader(data, batch_size=8, num_workers=2, prefetch_factor=factor)); ready = 0
        for step in range(100):
            ready += bool(data.made[8 * step:8 * step + 8].all()); next(it); time.sleep(.05)
        out[factor] = ready
    return out


def busy():
    """Steps in 4 seconds: with the default loader, with 2 workers, and with one batch used again and again."""
    out = {}
    for name, workers in (('0 workers', 0), ('2 workers', 2), ('one batch again and again', None)):
        data = Pages(); one = data[0]; it = None if workers is None else iter(DataLoader(data, batch_size=8, num_workers=workers)); n = 0; end = time.perf_counter() + 4
        while time.perf_counter() < end:
            one if it is None else next(it); time.sleep(.05); n += 1
        out[name] = n
    return out


def cheap():
    """Batches of 8 windows of the book handed over in half a second, nothing else done. Rough: three repeats."""
    data = Windows(train_ids, 64); out = {}
    for workers in (0, 1, 2):
        out[workers] = []
        for _ in range(3):
            it = iter(DataLoader(data, batch_size=8, sampler=RandomSampler(data, replacement=True, num_samples=10 ** 7), num_workers=workers)); next(it); n = 0; end = time.perf_counter() + .5
            while time.perf_counter() < end: next(it); n += 1
            out[workers].append(n); del it
    return out


class Who(Dataset):
    def __len__(self): return 8
    def __getitem__(self, i): return os.getpid()


def pids():
    out = {}
    for keep in (False, True):
        loader = DataLoader(Who(), batch_size=2, num_workers=2, persistent_workers=keep); out[str(keep)] = len({int(p) for _ in range(3) for b in loader for p in b}); del loader
    return out


class Turn(Dataset):
    def __len__(self): return 12
    def __getitem__(self, i): return get_worker_info().id
def turns(): return [int(b[0]) for b in DataLoader(Turn(), batch_size=2, num_workers=3)]


def private_mb():
    r = {l.split(':')[0]: int(l.split()[1]) * 1024 / 1e6 for l in open('/proc/self/smaps_rollup') if ':' in l and l.split()[1].isdigit()}
    return r['Private_Dirty'] + r['Private_Clean']


class Big(Dataset):
    """2,000,000 whole numbers, all read once by each worker. Item: megabytes of its own that the worker holds before and after."""
    def __init__(self, as_tensor): n = 2_000_000; self.all = torch.arange(n) if as_tensor else list(range(n))
    def __len__(self): return 2
    def __getitem__(self, i):
        a = private_mb()
        if isinstance(self.all, list):
            for v in self.all: pass
        else: self.all.sum()
        return a, private_mb()


def memory():
    out = {}
    for name in ('list', 'tensor'):
        a = private_mb(); data = Big(name == 'tensor'); out[name] = {'in the main process': round(private_mb() - a), 'workers': [[round(float(v), 1) for v in b] for b in DataLoader(data, batch_size=None, num_workers=2)]}; del data
    return out


class Draws(Dataset):
    def __len__(self): return 8
    def __getitem__(self, i): return get_worker_info().id if get_worker_info() else -1, int(torch.randint(1000, (1,))), int(np.random.randint(1000)), random.randrange(1000)


def draws():
    """The generators that everybody shares: two epochs, two workers; then again after reseeding at the start of each epoch."""
    def epoch(loader): return [[v.tolist() for v in b] for b in loader]
    out = {}
    torch.manual_seed(0); l = DataLoader(Draws(), batch_size=4, num_workers=2); out['plain'] = [epoch(l), epoch(l)]
    def again(): torch.manual_seed(0); return epoch(l)
    out['manual_seed at every epoch'] = [again(), again()]
    def init(worker): torch.manual_seed(worker)
    l2 = DataLoader(Draws(), batch_size=4, num_workers=2, worker_init_fn=init); out['worker_init_fn with the worker number only'] = [epoch(l2), epoch(l2)]
    torch.manual_seed(0); l3 = DataLoader(Draws(), batch_size=4, num_workers=2, persistent_workers=True); out['persistent'] = [epoch(l3), epoch(l3)]
    torch.manual_seed(0); random.seed(0); np.random.seed(0); a = [random.randrange(1000), int(np.random.randint(1000))]; torch.manual_seed(0); out['manual_seed leaves random and NumPy alone in the main process'] = [random.randrange(1000), int(np.random.randint(1000))] != a
    return out


def own():
    """crops.py's own generator, repaired in worker_init_fn, and kept workers."""
    from crops import Crops
    def init(worker): info = get_worker_info(); info.dataset.rng = np.random.default_rng(info.seed)
    out = {}
    for name, kw in (('as it is', {}), ('worker_init_fn', {'worker_init_fn': init}), ('persistent', {'persistent_workers': True})):
        torch.manual_seed(1); l = DataLoader(Crops(), batch_size=4, num_workers=2, **kw); out[name] = [[b[2].tolist() for b in l] for _ in range(2)]
    return out


class Both(Dataset):
    def __len__(self): return 6
    def __getitem__(self, i): return i, int(torch.randint(1000, (1,)))
class ByNumber(Both):
    def __getitem__(self, i): return i, int(torch.randint(1000, (1,), generator=torch.Generator().manual_seed(i)))


def order():
    """The same seed with 0, 1, 2 workers: order of the items, and the random numbers drawn inside them."""
    out = {}
    for name, D in (('shared generator', Both), ('a generator from the number of the item', ByNumber)):
        for w in (0, 1, 2):
            torch.manual_seed(0); g = torch.Generator().manual_seed(0); l = DataLoader(D(), batch_size=2, shuffle=True, generator=g, num_workers=w); out[f'{name}, {w}'] = [v for v in zip(*[torch.cat(c).tolist() for c in zip(*l)])]
    return out


def ahead_state():
    """Stop after 3 batches, save the generator's state, go on from it: which batches come?"""
    data = Windows(train_ids, 64); out = {}
    for w in (0, 2):
        g = torch.Generator().manual_seed(0); s = RandomSampler(data, replacement=True, num_samples=800, generator=g); l = DataLoader(data, batch_size=8, sampler=s, num_workers=w)
        alls = []; state = None
        for k, (x, y) in enumerate(l):
            alls.append(x)
            if k == 2: state = g.get_state()
        g2 = torch.Generator(); g2.set_state(state); s2 = RandomSampler(data, replacement=True, num_samples=800 - 24, generator=g2); first = next(iter(DataLoader(data, batch_size=8, sampler=s2)))[0]
        out[w] = [k for k, x in enumerate(alls) if torch.equal(x, first)]      # 3 would be right
    return out


def resume():
    """The table on the book: 60 steps without a stop, and 25 steps, a stop, 35 more with the place kept as (seed, items taken). Bit for bit."""
    import torch.nn.functional as F
    torch.use_deterministic_algorithms(True); data = Windows(train_ids, 64)
    def loader(taken, w):
        perm = torch.randperm(len(data), generator=torch.Generator().manual_seed(0)).tolist(); return DataLoader(data, batch_size=8, sampler=perm[taken:], num_workers=w)
    def run(table, opt, it, n):
        L = []
        for _ in range(n):
            x, y = next(it); loss = F.cross_entropy(table[x].reshape(-1, 65), y.reshape(-1)); loss.backward(); opt.step(); opt.zero_grad(); L.append(loss.item())
        return L
    new = lambda: (lambda t: (t, torch.optim.AdamW([t], lr=.03, weight_decay=0.)))(torch.zeros(65, 65, requires_grad=True))
    t, o = new(); whole = run(t, o, iter(loader(0, 2)), 60); out = {}
    for name, taken in (('place kept', 200), ('place forgotten', 0)):
        t1, o1 = new(); a = run(t1, o1, iter(loader(0, 2)), 25); t2, o2 = new(); t2.data.copy_(t1.data); o2.load_state_dict(o1.state_dict()); b = run(t2, o2, iter(loader(taken, 2)), 35)
        out[name] = {'step 25': [round(whole[25], 4), round(b[0], 4)], 'all equal': a + b == whole}
    return out


class Broken(Pages):
    def __getitem__(self, i): return {}['page']
class Dies(Pages):
    def __getitem__(self, i): os._exit(1)
class Lines(IterableDataset):
    def __iter__(self): yield from open('book.txt', encoding='ascii')
class SharedLines(IterableDataset):
    def __iter__(self):
        me = get_worker_info(); part, parts = (me.id, me.num_workers) if me else (0, 1)
        for n, line in enumerate(open('book.txt', encoding='ascii')):
            if n % parts == part: yield line


def messages():
    from stream import Stream
    d = Windows(train_ids, 64); wrong = Windows(torch.tensor([2, 0, 0, 1, 0, 2, 0, 0, 2]), 4); Windows.__len__, keep = (lambda s: len(s.ids)), Windows.__len__
    out = {'length of the text': error(lambda: [0 for _ in DataLoader(wrong, batch_size=2)]), 'length of the text, batches before': 0}
    try:
        for _ in DataLoader(wrong, batch_size=2): out['length of the text, batches before'] += 1
    except RuntimeError: pass
    Windows.__len__ = keep
    out |= {'error in a worker': error(lambda: next(iter(DataLoader(Broken(), num_workers=1)))), 'dead worker': error(lambda: next(iter(DataLoader(Dies(), num_workers=1)))),
            'stream, shuffle': error(lambda: DataLoader(Stream(), shuffle=True)), 'stream, len': error(lambda: len(DataLoader(Stream()))), 'stream, number': error(lambda: Stream()[0]),
            'many workers': warning(lambda: DataLoader(d, num_workers=100)), 'pin without a card': warning(lambda: next(iter(DataLoader(d, pin_memory=True)))),
            'pin_memory() without a card': error(lambda: torch.zeros(3).pin_memory().is_pinned()), 'start method': torch.multiprocessing.get_start_method(), 'collate': {'numbers': str(next(iter(DataLoader([1, 2], batch_size=2)))), 'dicts': str(next(iter(DataLoader([{'a': 1}, {'a': 2}], batch_size=2)))), 'strings': str(next(iter(DataLoader(['see', 'he'], batch_size=2))))}}
    n = lambda D, w: sum(len(b) for b in DataLoader(D(), batch_size=8, num_workers=w)); out['paragraphs'] = {'0 workers': n(Lines, 0), '2 workers': n(Lines, 2), '2 workers, shared': n(SharedLines, 2)}
    return out


def spawn():
    """The tick list also works when the workers start anew, as on a Mac."""
    return count(1, multiprocessing_context='spawn')[0:2]


def once():
    """In one epoch each window comes once."""
    seen = torch.cat([x[:, 0] * 0 + 1 for x, y in DataLoader(Windows(torch.arange(1000), 64), batch_size=8, shuffle=True)]); a = sorted(int(x[0]) for x, y in DataLoader(Windows(torch.arange(1000), 64), batch_size=None, shuffle=True)); return a == list(range(936)) and len(seen) == 936


def fill():
    """Section 3's loss with -100 as the filler of y, and whether the loader can save its place itself."""
    import torch.nn.functional as F
    from torch.nn.utils.rnn import pad_sequence
    w = [torch.tensor(v) for v in ([2, 0, 0], [1, 0], [2, 0, 0, 2])]; table = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]]).log()
    x = pad_sequence([v[:-1] for v in w], batch_first=True); y = pad_sequence([v[1:] for v in w], batch_first=True, padding_value=-100)
    return {'y': y.tolist(), 'loss': round(F.cross_entropy(table[x].reshape(-1, 3), y.reshape(-1)).item(), 4), 'the loader has a state_dict': hasattr(DataLoader(Who()), 'state_dict')}


class Counters(Dataset):
    def __init__(self): self.tensor = torch.zeros(1); self.array = np.zeros(1); self.number = 0
    def __len__(self): return 8
    def __getitem__(self, i): self.tensor += 1; self.array += 1; self.number += 1; return i


def shared():
    """Three counters in the dataset, one worker, each way of starting it: what does this program see afterwards?"""
    out = {}
    for m in ('fork', 'spawn', 'forkserver'):
        d = Counters(); list(DataLoader(d, batch_size=2, num_workers=1, multiprocessing_context=m)); out[m] = {'tensor': int(d.tensor), 'array': int(d.array[0]), 'number': d.number}
    return out


def exact():
    """Ten steps with dropout, a stop after five, the place in the data kept: PyTorch's generator restored before or after the loader is started, or the loader with a generator of its own."""
    def run(first, n, state=None, late=False, own=False):
        l = DataLoader(torch.arange(80.), batch_size=4, sampler=range(first * 4, 80), generator=torch.Generator() if own else None)
        if state is not None and not late: torch.set_rng_state(state)
        it = iter(l)
        if state is not None and late: torch.set_rng_state(state)
        return [torch.nn.functional.dropout(next(it), .5).sum().item() for _ in range(n)], torch.get_rng_state()
    out = {}
    for name, late, own in (('restored first', False, False), ('loader started first', True, False), ('own generator, restored first', False, True), ('own generator, loader started first', True, True)):
        torch.manual_seed(0); whole, _ = run(0, 10, own=own); torch.manual_seed(0); _, state = run(0, 5, own=own); rest, _ = run(5, 5, state, late, own); out[name] = sum(a == b for a, b in zip(whole[5:], rest))
    return out


def epochs():
    """The order of three epochs with the same seed: new workers in each, or kept ones."""
    return {str(p): [b.tolist() for l in [DataLoader(range(6), batch_size=6, shuffle=True, generator=torch.Generator().manual_seed(0), num_workers=1, persistent_workers=p)] for _ in range(3) for b in l] for p in (False, True)}


def wrong():
    """crops.py with worker_init_fn=torch.manual_seed: both columns, two epochs."""
    from crops import Crops
    torch.manual_seed(1); l = DataLoader(Crops(), batch_size=4, num_workers=2, worker_init_fn=torch.manual_seed); return {'own': [[b[2].tolist() for b in l] for _ in range(2)], 'torch': [[b[3].tolist() for b in l] for _ in range(2)]}


def spawned():
    """A spawned worker's own memory, in MB, before it reads the tensor."""
    return [round(float(v), 1) for v in next(iter(DataLoader(Big(False), batch_size=None, num_workers=1, multiprocessing_context='spawn')))]


def late():
    """shuffle=True without generator=, no workers: PyTorch's generator restored after iter(loader). Is the order the one that was running?"""
    def order(state=None):
        it = iter(DataLoader(range(40), batch_size=4, shuffle=True))
        if state is not None: torch.set_rng_state(state)
        return [b.tolist() for b in it]
    torch.manual_seed(0); first = torch.get_rng_state(); whole = order(); torch.manual_seed(5); return order(first) == whole


def way_out():
    """shuffle=True alone, dropout, stopped after 5 of 10 batches. The state from before the epoch is set, the loader started, the used batches thrown away, the state of the middle restored: equal steps of 5. And the short recipe: start, then restore the middle."""
    def run(n, before=None, middle=None, skip=0, w=0):
        if before is not None: torch.set_rng_state(before)
        start = torch.get_rng_state(); it = iter(DataLoader(torch.arange(40.), batch_size=4, shuffle=True, num_workers=w)); [next(it) for _ in range(skip)]
        if middle is not None: torch.set_rng_state(middle)
        out = [torch.nn.functional.dropout(next(it), .5).tolist() for _ in range(n)]; return out, start, torch.get_rng_state()
    out = {}
    for w in (0, 2):
        torch.manual_seed(0); whole = run(10, w=w)[0]; torch.manual_seed(0); _, before, middle = run(5, w=w); torch.manual_seed(9)
        eq = lambda rest: sum(a == b for a, b in zip(whole[5:], rest)); out[str(w)] = {'way out': eq(run(5, before, middle, 5, w)[0]), 'start, then restore the middle': eq(run(5, None, middle, 0, w)[0])}
    return out


def tight():
    """The count of pages.py with two workers and other steps: batches ready of 100, by ms of a step."""
    out = {}
    for ms in (38, 39, 42, 38, 39, 42):
        data = Pages(); it = iter(DataLoader(data, batch_size=8, num_workers=2)); ready = 0
        for k in range(100): ready += bool(data.made[8 * k:8 * k + 8].all()); next(it); time.sleep(ms / 1000)
        out.setdefault(str(ms), []).append(ready)
    return out


if __name__ == '__main__': print(json.dumps(globals()[sys.argv[1]]()))
