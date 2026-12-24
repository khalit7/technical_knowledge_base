import json, os, sys, time, torch
R = {}; d = 'cuda'; wait = torch.cuda.synchronize; clock = time.perf_counter; A = lambda: round(torch.cuda.memory_allocated() / 1e6, 2); Z = lambda: round(torch.cuda.memory_reserved() / 1e6, 2)
total = torch.cuda.get_device_properties(0).total_memory; R['card, MB'] = total / 1e6; torch.zeros(1, device=d); f, t = torch.cuda.mem_get_info(); R['used on the card, not by tensors, MB'] = round((t - f) / 1e6 - Z(), 1)
torch.cuda.empty_cache(); R['one number'] = [A(), Z()] ; o = torch.zeros(1, device=d); R['one number'] = [torch.cuda.memory_allocated(), torch.cuda.memory_reserved()]; del o; torch.cuda.empty_cache()
# a kept block again, or new memory from the driver
a, b = [], []
for _ in range(12):
    torch.cuda.empty_cache(); wait(); s = clock(); x = torch.empty(250_000_000, device=d); a.append(1e3 * (clock() - s)); del x; s = clock(); x = torch.empty(250_000_000, device=d); b.append(1e3 * (clock() - s)); del x
med = lambda t: [round(v, 4) for v in (sorted(t)[len(t) // 2], min(t), max(t))]; R['ms for 1,000 MB: from the driver, from what is kept'] = [med(a[2:]), med(b[2:])]; torch.cuda.empty_cache()
# del while the card still works
q = torch.randn(8192, 8192, device=d); q @ q; wait(); r = q @ q; before = A(); s = clock(); del r; R['del while the card works: ms, MB before and after'] = [round(1e3 * (clock() - s), 4), before, A()]; wait(); del q; torch.cuda.empty_cache()
# the every-second-one case: does emptying help, what does help
torch.cuda.set_per_process_memory_fraction(1e9 / total)
def full(): return [torch.zeros(2_500_000, device=d) for _ in range(90)]
def ask(mb=100):
    try: torch.zeros(mb * 250_000, device=d); return 'works'
    except torch.OutOfMemoryError as e: return str(e)
k = full(); del k[::2]; m = [A(), Z()]; torch.cuda.empty_cache(); R['every second, empty_cache'] = [m, [A(), Z()], ask()]; R['every second, smaller asks'] = {mb: ask(mb)[:12] for mb in (5, 10, 11, 20, 50)}
c = [t.cpu() for t in k]; del k; R['kept ones moved to the CPU'] = [A(), Z(), ask(), Z()]; torch.cuda.empty_cache()
k = full(); R['nothing dropped'] = ask(); del k; torch.cuda.empty_cache()
# the error caught: is the block of the failed line free again?
k = full()
try: big = torch.zeros(25_000_000, device=d)
except torch.OutOfMemoryError: pass
del k; R['caught, then all dropped'] = [A(), Z(), ask()]
print(json.dumps(R))
