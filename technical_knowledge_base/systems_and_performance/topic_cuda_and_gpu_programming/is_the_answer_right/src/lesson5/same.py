"""The same twice? Random numbers, the GPT trained twice, one table of slopes added 20 times (default and deterministic, with times), and what two cards answer. Usage: python same.py [two]"""
import hashlib, os, statistics, sys, time, torch
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)) + "/../../../../topic_pytorch_ecosystem/src/model")
from model import GPTConfig, get_batch, make_model, make_optimizer, train_step
bits = lambda t: hashlib.sha256(t.detach().cpu().contiguous().numpy().tobytes()).hexdigest()[:12]
D = torch.use_deterministic_algorithms

def ms(fn, repeats=21):                                      # median time between two marks on the card, after warming up (as in kit.py)
    end = time.perf_counter() + .3
    while time.perf_counter() < end: fn(); torch.cuda.synchronize()
    t = []
    for _ in range(repeats):
        a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        a.record(); fn(); b.record(); b.synchronize(); t.append(a.elapsed_time(b))
    return statistics.median(t)

def gpt(device, steps=101):
    torch.manual_seed(0); m = make_model(GPTConfig(), device); o = make_optimizer(m); L = []
    for s in range(steps): x, y = get_batch(m.cfg, s, device); L.append(train_step(m, o, x, y).item())
    return L, torch.cat([p.detach().flatten() for p in m.parameters()]).cpu()

def operations(device):                                      # big inputs made on the processor, so every card gets the same bits
    g = torch.Generator().manual_seed(1); n = 1 << 20
    x = torch.randn(n, generator=g); where = torch.randint(0, 43, (n,), generator=g); a = torch.randn(512, 256, generator=g); b = torch.randn(256, 1024, generator=g)
    rows = torch.randn(n // 8, 256, generator=g); wr = where[:n // 8]
    x, where, a, b, rows, wr = (t.to(device) for t in (x, where, a, b, rows, wr))
    return {"index_add_, 131,072 rows of 256 into 43 rows": lambda: torch.zeros(43, 256, device=device).index_add_(0, wr, rows), "cumsum, 1,048,576 numbers": lambda: x.cumsum(0),
            "matmul (512 x 256) @ (256 x 1024)": lambda: a @ b, "sum, 1,048,576 numbers": lambda: x.sum(), "softmax, 512 rows of 256": lambda: a.softmax(-1)}

if sys.argv[1:] == ["two"]:
    for name in operations("cuda:0"):
        A, B = (operations(d)[name]().cpu() for d in ("cuda:0", "cuda:1")); print(f"two cards | {name} | same bits {bits(A) == bits(B)} | largest difference {(A - B).abs().max().item():.3g}")
    r = []
    for d in ("cuda:0", "cuda:1"): torch.cuda.set_device(d); torch.cuda.manual_seed(0); r.append(torch.randn(100000, device=d).cpu())
    print("two cards | randn, seed 0 | same bits", bits(r[0]) == bits(r[1]))
    (la, pa), (lb, pb) = gpt("cuda:0"), gpt("cuda:1"); print(f"two cards | GPT, 101 steps | same losses {la == lb} | same bits {bits(pa) == bits(pb)} | {la[100]:.6f} {lb[100]:.6f} | parameters differ by {(pa - pb).abs().max().item():.3g}"); print([torch.cuda.get_device_name(i) for i in (0, 1)], [torch.cuda.get_device_properties(i).multi_processor_count for i in (0, 1)]); sys.exit()
for d in ("cpu", "cuda", "cuda"): torch.manual_seed(0); print("randn, seed 0 |", d, "|", [round(v, 4) for v in torch.randn(3, device=d).tolist()])
O = operations("cuda")
for det in (False, True):
    D(det)
    for name, f in O.items(): out = [f().cpu() for _ in range(20)]; print(f"20 times | {'deterministic' if det else 'default'} | {name} | different answers {len({bits(o) for o in out})} | largest difference {max((o - out[0]).abs().max().item() for o in out):.3g} | largest number {out[0].abs().max().item():.4g} | {ms(f) * 1e3:.1f} us")
D(False); runs = [gpt("cuda") for _ in range(3)]
for k, (L, p) in enumerate(runs): print(f"GPT run {k + 1} | losses at step 0, 10, 100: {L[0]:.6f} {L[10]:.6f} {L[100]:.6f} | bits {bits(p)}")
Lc, pc = gpt("cpu"); L, p = runs[0]; first = next(i for i in range(101) if L[i] != Lc[i])
print(f"GPT processor | {Lc[0]:.6f} {Lc[10]:.6f} {Lc[100]:.6f} | first step with another loss {first} | largest parameter difference {(p - pc).abs().max().item():.3g}")
