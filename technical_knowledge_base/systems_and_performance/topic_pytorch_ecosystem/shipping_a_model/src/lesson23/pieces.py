"""Rough times behind section 7 and 8, apart from code/speed.py: the parts of the 8-bit kernels on one 4,096 by 4,096 layer, and one call of the compiled packages with the check of the inputs off and on. Prints JSON. usage (in the folder of the packages): python -B pieces.py layer | calls"""
import json, statistics as st, sys, time, torch
torch.set_num_threads(4); torch.set_grad_enabled(False)
def clock(F, times):   # in turns
    T = {k: [] for k in F}
    for i in range(times + 3):
        for k, f in F.items():
            s = time.perf_counter(); f(); T[k].append(1000 * (time.perf_counter() - s))
    return {k: [round(g(v[3:]), 3) for g in (st.median, min, max)] for k, v in T.items()}
if sys.argv[1] == 'layer':
    w = torch.randint(-128, 128, (4096, 4096), dtype=torch.int8); t = w.t(); small = [torch.randint(-128, 128, s, dtype=torch.int8).t() for s in ((768, 256), (256, 256), (1024, 256), (256, 1024)) for _ in range(4)]; f = torch.randn(4096, 4096).t(); u = torch.randint(0, 255, (1, 4096), dtype=torch.uint8); r = torch.randn(1, 4096)
    print(json.dumps(clock({'copy to float32': lambda: t.to(torch.float32), 'copy the 16 matrices of the small GPT': lambda: [m.to(torch.float32).numel() for m in small], 'sum of the weights': lambda: t.sum(dim=0, keepdim=True, dtype=torch.int32), '8-bit multiplication, 1 row': lambda: torch._int_mm(u, t), 'float32 multiplication, 1 row': lambda: torch.mm(r, f)}, 21)))
else:
    from trained import x; load = torch._inductor.aoti_load_package; a, b = load('package.pt2'), load('shipped.pt2'); print(json.dumps(clock({'float32': lambda: a(x), '8 bits': lambda: b(x)}, 101)))
