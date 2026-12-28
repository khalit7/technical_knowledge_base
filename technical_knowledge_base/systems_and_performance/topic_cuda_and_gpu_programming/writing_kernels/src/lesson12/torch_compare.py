"""PyTorch's sum, softmax and LayerNorm beside the page's kernels: the same inputs, all launched from Python and timed by the same method (world's kit.py: between two events, the middle of 21 after 0.2 s of warming up).
usage: torch_compare.py <library> times | values. Lines: what | µs; or what | wrong places | largest relative (softmax) or absolute (LayerNorm) difference"""
import ctypes, os, sys, torch, torch.nn.functional as F
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)) + '/../../../src/world'); from kit import card_ms, address as A, stream
L = ctypes.CDLL(sys.argv[1]); inf, nan = float('inf'), float('nan')
def go(r): assert r == 0, r
def ready(run, *t): a, s = [A(q) for q in t], stream(); return lambda *k: go(run(*k, *a, t[0].shape[0], s))      # the addresses are looked up before the clock starts
ours_soft = lambda x, y, way=1: go(L.run_softmax(way, A(x), A(y), x.shape[0], stream()))
def ready_norm(*t): a, s = [A(q) for q in t], stream(); return lambda: go(L.run_layernorm(*a, t[0].shape[0], s))
ours_norm = lambda x, a, b, y: go(L.run_layernorm(A(x), A(a), A(b), A(y), x.shape[0], stream()))
def close(got, want, rel, ab=0): return (got == want) | (got.isnan() & want.isnan()) | (want.isfinite() & ((got - want).abs() <= rel * want.abs() + ab))      # lesson 5's close_enough
if sys.argv[2] == 'times':
    n = 1 << 27; x = (torch.arange(n, device='cuda') * 7 % 23 * .25).float(); s = torch.zeros(1, device='cuda')
    print(f'sum, PyTorch | {card_ms(lambda: x.sum()) * 1e3:.2f}')
    for b in (131072, 32768, 512): print(f'sum, ours, {b} thread blocks | {card_ms(lambda: go(L.run_sum(A(x), A(s), n, b, stream()))) * 1e3:.2f}')
    big = torch.empty(1 << 28, device='cuda')
    def busy(f):      # the card is kept busy first, so the launch waits in the queue and Python's own calls do not count
        t = []
        for _ in range(60):
            a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True); big.fill_(1.); a.record(); f(); b.record(); b.synchronize(); t.append(a.elapsed_time(b) * 1e3)
        return sorted(t[20:])[20]
    for rows in (1 << 21, 2048):
        q = x[:rows * 64].view(rows, 64) - 3; y = torch.empty_like(q)
        for name, f in (('formula, one thread per row', lambda: ours_soft(q, y, 0)), ('ours', (lambda f: lambda: f(1))(ready(L.run_softmax, q, y))), ('ours, addresses looked up inside the clock', lambda: ours_soft(q, y)), ('PyTorch', lambda: torch.softmax(q, -1)), ('PyTorch into the same y', lambda: torch.softmax(q, -1, out=y))): print(f'softmax, {rows} rows, {name} | {card_ms(f) * 1e3:.2f}')
        if rows == 2048:
            for name, f in (('nothing', lambda: None), ('ours', (lambda f: lambda: f(1))(ready(L.run_softmax, q, y))), ('PyTorch', lambda: torch.softmax(q, -1))): print(f'card busy before, softmax, {rows} rows, {name} | {busy(f):.2f}')
        q = x[:rows * 64].view(rows // 4, 256) - 3; y = torch.empty_like(q); a = torch.rand(256, device='cuda') + .5; b = torch.rand(256, device='cuda')
        for name, f in (('ours', ready_norm(q, a, b, y)), ('PyTorch', lambda: F.layer_norm(q, (256,), a, b, 1e-5))): print(f'layernorm, {rows // 4} rows, {name} | {card_ms(f) * 1e3:.2f}')
else:
    torch.manual_seed(0); worst = 0; wrong = {}
    for rows in (1, 7, 8, 9, 2048, 2049):
        bad = big = 0
        for k in range(20):
            x = torch.randn(rows + 8, 64, device='cuda') * 3; y = torch.full_like(x, nan); ours_soft(x[:rows], y); want = torch.softmax(x[:rows].double(), -1)
            bad += (~close(y[:rows], want, 1e-5)).sum().item() + (~y[rows:].isnan()).sum().item(); big = max(big, ((y[:rows] - want) / want).abs().max().item())
        print(f'softmax, {rows} rows, 20 launches | {bad} | {big:.1e}')
    x = torch.randn(2048, 64, device='cuda') * 3; t = torch.softmax(x, -1); w = torch.softmax(x.double(), -1); print(f'PyTorch softmax in 32 bits | {(~close(t, w, 1e-5)).sum().item()} | {((t - w) / w).abs().max().item():.1e}')
    R = {'ordinary': [1., 2., 3., 4.], 'a score of 100': [100., 2., 3., 4.], 'scores near -200': [-200., -201., -202., -203.], 'one -inf': [-inf, 2., 3., 4.], 'all -inf': [-inf] * 4, 'one NaN': [nan, 2., 3., 4.], 'one +inf': [inf, 2., 3., 4.]}
    for name, v in R.items():
        x = torch.tensor(v, device='cuda').repeat_interleave(16)[None]; y = torch.full_like(x, 7.); z = y.clone(); ours_soft(x, y, 0); ours_soft(x, z); p = torch.softmax(x, -1)
        print(f'row: {name} | formula {[round(float(q), 5) for q in y[0, ::16]]} | ours {[round(float(q), 5) for q in z[0, ::16]]} | PyTorch {[round(float(q), 5) for q in p[0, ::16]]} | {(~close(z, p, 1e-5)).sum().item()} wrong')
    x = torch.tensor([1., 2., 3., 100.], device='cuda'); print('by hand in PyTorch', (x.exp() / x.exp().sum()).tolist(), torch.softmax(x, -1).tolist())
    x = torch.tensor([1., 2., 3., 12.], device='cuda').half(); print('16 bits, by hand', (x.exp() / x.exp().sum()).tolist(), 'torch.softmax', torch.softmax(x, -1).tolist())
    a = torch.rand(256, device='cuda') + .5; b = torch.rand(256, device='cuda')
    for mean in (0, 3000):
        for rows in (1, 7, 8, 9, 512):
            big = tb = 0
            for k in range(20):
                x = torch.randn(rows, 256, device='cuda') + mean; y = torch.full((rows + 8, 256), nan, device='cuda'); ours_norm(x, a, b, y); want = F.layer_norm(x.double(), (256,), a.double(), b.double()); assert y[rows:].isnan().all()
                big = max(big, (y[:rows] - want).abs().max().item()); tb = max(tb, (F.layer_norm(x, (256,), a, b) - want).abs().max().item())
            print(f'layernorm, mean {mean}, {rows} rows, 20 launches | ours {big:.1e} | PyTorch {tb:.1e}')
    x = torch.randn(8, 256, device='cuda'); x[3, 5] = nan; x[5, 9] = inf; x[6] = 2.; y = torch.empty_like(x); ours_norm(x, a, b, y); p = F.layer_norm(x, (256,), a, b); print('layernorm with NaN, inf and a constant row:', (~close(y, p, 1e-4, 1e-5)).sum().item(), 'wrong')
