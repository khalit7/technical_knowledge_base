"""The row "CUDA out of memory" of "Three rows, followed to the end", measured for this page (review 2).
The small GPT, 64 windows, a limit of 390 MB; four ways, timed in turns. On a card: python oom.py"""
import gc, os, statistics, sys, time
import torch
from torch.utils.checkpoint import checkpoint
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../src/model"))
from model import GPTConfig, get_batch, make_model
total = torch.cuda.get_device_properties(0).total_memory
def clean(): gc.collect(); torch.cuda.empty_cache()
def limit(mb): torch.cuda.set_per_process_memory_fraction(mb * 1e6 / total if mb else 1.0)
def build(way="as it is", **cfg):
    cfg = GPTConfig(**cfg); model = make_model(cfg, "cuda"); x, y = get_batch(cfg, 0, "cuda"); opt = torch.optim.AdamW(model.parameters(), lr=6e-4)
    if way == "checkpointing":                     # all blocks but the last
        for block in list(model.blocks)[:-1]: block.forward = (lambda f: lambda x: checkpoint(f, x, use_reentrant=False))(block.forward)
    def train_step():
        if way == "4 pieces":
            for a, b in zip(x.chunk(4), y.chunk(4)): scores, loss = model(a, b); (loss / 4).backward()
        elif way == "16 bits":
            with torch.autocast("cuda", dtype=torch.bfloat16): scores, loss = model(x, y)
            loss.backward()
        else: scores, loss = model(x, y); loss.backward()          # scores stay alive, as in lesson 13
        opt.step(); opt.zero_grad()
    return train_step
def two_numbers(train_step):
    for _ in range(3): train_step()
    stays = torch.cuda.memory_allocated(); torch.cuda.reset_peak_memory_stats(); train_step()
    return stays / 1e6, torch.cuda.max_memory_allocated() / 1e6
def peaks(name, sizes, **cfg):
    for n in sizes:
        clean(); print(f"{name}, {n:2} windows: stays {two_numbers(build(batch_size=n, **cfg))[0]:.1f}", end=""); clean(); print(f", peak {two_numbers(build(batch_size=n, **cfg))[1]:.1f}", flush=True)
print("torch", torch.__version__)
peaks("small GPT", (8, 16, 24, 64)); peaks("width 512", (4, 8, 16, 24, 32, 64), d_model=512); peaks("width 1,024", (1, 8, 16, 24, 32, 40, 64), d_model=1024)
def run(way, mb, **cfg):
    clean(); limit(mb); step, n = build(way, **cfg), 0
    try:
        for _ in range(8): step(); n += 1
        print(f"limit {mb}, {way}: 8 steps")
    except torch.OutOfMemoryError as e: print(f"limit {mb}, {way}: stops in step {n + 1}\n   ", str(e)[:430])
    del step; clean(); limit(0)
for way in ("as it is", "16 bits", "checkpointing", "4 pieces"): run(way, 390, batch_size=64)
run("as it is", 500, d_model=1024, batch_size=1)
WAYS = ("as it is", "16 bits", "checkpointing", "4 pieces")
for n in (8, 64):
    top = {}
    for way in WAYS: clean(); top[way] = two_numbers(build(way, batch_size=n))[1]
    clean(); steps = {way: build(way, batch_size=n) for way in WAYS}; ms = {way: [] for way in WAYS}
    for r in range(9):
        for way in WAYS if r % 2 else WAYS[::-1]:
            for _ in range(5): steps[way]()
            torch.cuda.synchronize(); t = time.perf_counter()
            for _ in range(80): steps[way]()
            torch.cuda.synchronize(); ms[way].append((time.perf_counter() - t) / 80 * 1e3)
    for way in WAYS: v = ms[way][1:]; print(f"{n:2} windows, {way:14} peak {top[way]:5.1f} MB  {statistics.median(v):.2f} ms ({min(v):.2f} to {max(v):.2f})")
    del steps
