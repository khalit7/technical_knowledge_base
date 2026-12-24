"""What lesson 6 needs a card for, on card 0 (under a minute, with the lock "bench": sh on_card.sh). Writes card.json.
1. A larger copy of the course's small GPT, a real step of about 50 ms, fed by pages.py's slow pages with 0, 1 and 2 workers: batches and pages ready.  2. pin_memory in the loader.
3. The four ways to copy a batch: had the copy ended when Python came back?  4. Memory changed or read too early.  5. A card used inside a forked worker."""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/code']
import ptw
dev = ptw.use_card()
import torch
from torch.utils.data import DataLoader, Dataset
from pages import Pages
from windows import data as windows
import model as M
back_only = sys.argv[1:] == ['back']                       # only the way back again
torch.set_num_threads(1); out = json.load(open(H + '/card.json')) if back_only else {'card': torch.cuda.get_device_name(0), 'torch': torch.__version__}
wait = torch.cuda.synchronize


def setup(width):
    torch.manual_seed(0); net = M.GPT(M.GPTConfig(vocab_size=65, block_size=160, n_layer=8, d_model=width, n_head=16)).to(dev); return net, torch.optim.AdamW(net.parameters(), lr=1e-4, fused=True)
def step(net, opt, x, y): _, loss = net(x, y); loss.backward(); opt.step(); opt.zero_grad(); return loss.item()


def feed(width, workers, x):
    """100 steps of a model of this width, fed with pages.py's slow pages."""
    net, opt = setup(width); step(net, opt, x, x); data = Pages(); it = iter(DataLoader(data, batch_size=8, num_workers=workers)); ready = pages = 0; losses = []; ms = []; begin = time.perf_counter()
    for k in range(100):
        t = data.made[8 * k:8 * k + 8]; ready += bool(t.all()); pages += int(t.sum()); a, b = next(it); t0 = time.perf_counter(); losses.append(step(net, opt, a.to(dev), b.to(dev))); ms.append(1e3 * (time.perf_counter() - t0))   # .item() in step waits for the card
    done = {'batches ready': ready, 'pages ready': pages, 'loss first, last': [round(losses[0], 4), round(losses[-1], 4)], 'seconds for the 100 steps': round(time.perf_counter() - begin, 1), 'ms of a step: median, 5th, 95th of 100': [round(sorted(ms)[k], 1) for k in (50, 4, 95)]}
    return done, sum(p.numel() for p in net.parameters())


def gain():
    """40 rounds: copy a batch of 154 MB, then about 50 ms of work for the card. ms a round, and how long Python was at the copy line, for ordinary memory and for pinned memory with non_blocking=True; three times each, in turn."""
    big = torch.randn(8192, 8192, device=dev); big @ big; wait(); rows = {'ordinary': [], 'pinned': []}
    a = time.perf_counter(); [torch.mm(big, big) for _ in range(3)]; wait(); rows['ms of the work alone'] = round(1e3 * (time.perf_counter() - a), 1)
    plain = torch.ones(256, 3, 224, 224); pinned = plain.pin_memory()
    for _ in range(3):
        for name, x in (('ordinary', plain), ('pinned', pinned)):
            line = []; wait(); begin = time.perf_counter()
            for _ in range(40):
                a = time.perf_counter(); y = x.to(dev, non_blocking=True); line.append(1e3 * (time.perf_counter() - a))
                for _ in range(3): torch.mm(big, big)
            python = time.perf_counter() - begin; wait(); rows[name].append({'ms a round': round(1e3 * (time.perf_counter() - begin) / 40, 1), 'ms at the line, median': round(sorted(line)[20], 2), 'Python was done after, share of the whole': round(python / (time.perf_counter() - begin), 2)})
    return rows


if sys.argv[1:] == ['more']:                                # only a smaller model, and the gain of pinning
    out = json.load(open(H + '/card.json')); x = torch.randint(65, (8, 160), device=dev); out['width 1536'] = {w: feed(1536, w, x)[0] for w in (2, 3)}; torch.cuda.empty_cache(); out['gain'] = gain()
    json.dump(out, open(H + '/card.json', 'w'), indent=1); print(json.dumps({k: out[k] for k in ('width 1536', 'gain')}, indent=1)); raise SystemExit
if not back_only:
    x = torch.randint(65, (8, 160), device=dev); width = 1792; out['width'] = width; out['runs'] = {}      # 1536 takes 38 ms a step here, 2048 takes 61
    for workers in (0, 1, 2): out['runs'][workers], out['parameters'] = feed(width, workers, x); torch.cuda.empty_cache()

    out['pinned'] = {f'{w} workers, pin_memory={p}': next(iter(DataLoader(windows, batch_size=2, num_workers=w, pin_memory=p)))[0].is_pinned() for w in (0, 1) for p in (False, True)}

big = torch.randn(8192, 8192, device=dev); big @ big; wait(); n = 16_000_000
def busy(): [torch.mm(big, big) for _ in range(5)]          # about 80 ms of work in front of the copy
def fresh(pin): x = torch.ones(n); return x.pin_memory() if pin else x
if not back_only:
    pics = {}                                                 # 256 pictures of 3 x 224 x 224; the card idle; how long is Python at the line, and when is the copy done?
    for pin in (False, True):
        x = torch.ones(256, 3, 224, 224); x = x.pin_memory() if pin else x; rows = []
        for _ in range(6): wait(); a = time.perf_counter(); y = x.to(dev, non_blocking=True); b = time.perf_counter(); wait(); rows.append([1e3 * (b - a), 1e3 * (time.perf_counter() - a)])
        pics[f'pinned={pin}'] = {'ms at the line': [round(q[0], 2) for q in rows[1:]], 'ms until the copy is done': [round(q[1], 2) for q in rows[1:]]}
    out['a batch of 154 MB, non_blocking=True'] = pics; del x, y
    out['copies'] = {}
    for pin in (False, True):
        for nb in (False, True):
            rows = []
            for _ in range(5):
                x = fresh(pin); wait(); busy(); e = torch.cuda.Event(); y = x.to(dev, non_blocking=nb); e.record(); done = e.query(); x.zero_(); wait(); rows.append([done, int((y == 0).sum())])
            out['copies'][f'pinned={pin}, non_blocking={nb}'] = {'copy ended when Python came back': [r[0] for r in rows], f'zeros on the card, of {n}, after x.zero_() at once': [r[1] for r in rows]}
    x = fresh(True); busy(); y = x.to(dev, non_blocking=True); wait(); x.zero_(); wait(); out['copies']['waited before changing'] = int((y == 0).sum())
rows = []
for k in range(1, 6):                                       # another number in each try: z may get the memory of the last z, with the old numbers still in it
    y = torch.full((n,), float(k), device=dev); wait(); busy(); y = y * 1; z = y.to('cpu', non_blocking=True); early = int((z != k).sum()); wait(); rows.append([early, int((z != k).sum())])
out['back to the CPU, wrong numbers read at once, and after waiting'] = rows; out['the way back is pinned'] = z.is_pinned()


class OnCard(Dataset):
    def __len__(self): return 2
    def __getitem__(self, i): return torch.ones(1).to('cuda')
try: next(iter(DataLoader(OnCard(), num_workers=1)))
except Exception as e: out['card in a worker'] = ptw.scrub(str(e)).strip().split('\n')[-1]
if not back_only: out['width 1536'] = {w: feed(1536, w, torch.randint(65, (8, 160), device=dev))[0] for w in (2, 3)}; out['gain'] = gain()
json.dump(out, open(H + '/card.json', 'w'), indent=1); print(json.dumps(out, indent=1))
