"""Every number of the Reading tab that is neither in the world's numbers.json nor printed by build_it.py: writes out/numbers.json and the figures' data parts/20_js_fl_data.js.
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/compute.py   (about a minute)"""
import json, math, os, re, struct
from decimal import Decimal
from fractions import Fraction
import numpy as np
import torch
import torch.nn.functional as F
import grown
H = os.path.dirname(os.path.abspath(__file__)); np.seterr(all='ignore'); N = {}
exec(re.split(r'# --- \d+\n', open(H + '/build_it.py').read())[1].split('print(')[0])           # to_format
toy = lambda x: float(to_format(x, 3, 2))
FMT = {'fp16': torch.float16, 'bf16': torch.bfloat16, 'fp32': torch.float32, 'fp64': torch.float64}
s = lambda v: v if isinstance(v, str) else 'nan' if math.isnan(v) else ('inf' if v > 0 else '-inf') if math.isinf(v) else v
N['versions'] = dict(torch=torch.__version__.split('+')[0], numpy=np.__version__)

# 1 to 3: the toy, the formats, rounding
vals = [f / 16 for f in range(4)] + [(1 + f / 4) * 2.0 ** e for e in range(-2, 4) for f in range(4)]
assert all(toy(v) == v for v in vals) and len(vals) == 28
N['toy'] = dict(values=vals, mult=toy(1.25 * 1.25), over=s(toy(10 + 10)), under=toy(.25 / 16), cancel=toy(toy(1.25 * 1.25) - 1.5), true_cancel=1.25 ** 2 - 1.5)
t, seq = 0.0, []
for _ in range(12): t = toy(t + 1); seq.append(t)
N['toy'].update(ones=seq, order=[toy(toy(8 + 1) + 1), toy(8 + toy(1 + 1))])
L0 = math.log(math.exp(2) + math.e + 1)
N['stored'] = {k: torch.tensor(L0, dtype=torch.float64).to(d).item() for k, d in FMT.items()}; N['loss'] = L0; N['hex32'] = struct.pack('>f', L0).hex()
N['bits'] = {k: format(torch.tensor(L0).to(FMT[k]).view(torch.int16 if k != 'fp32' else torch.int32).item() & (0xffffffff if k == 'fp32' else 0xffff), '032b' if k == 'fp32' else '016b') for k in ('fp16', 'bf16', 'fp32')}
N['fraction'] = {k: (L0 / 2 - 1) * 2 ** m for k, m in dict(toy=2, bf16=7, fp16=10, fp32=23).items()}
N['finfo'] = {k: {a: getattr(torch.finfo(d), a) for a in ('eps', 'max', 'smallest_normal')} for k, d in FMT.items()}
up = lambda v, d: torch.nextafter(torch.tensor(v, dtype=d), torch.tensor(math.inf, dtype=d)).item() - torch.tensor(v, dtype=d).item()
N['gaps'] = {k: {str(v): up(v, d) for v in (0.107, 1., 2.4, 100., 1000., 2048., 256., 1e8)} for k, d in FMT.items()}
N['store999'] = torch.tensor(999.).bfloat16().item()
N['tenths'] = {}
for k, d in FMT.items():
    a, b, c = (torch.tensor(v, dtype=torch.float64).to(d) for v in (.1, .2, .3)); S = Fraction(a.item()) + Fraction(b.item()); r = (a + b).item(); g = up(.3, d)
    lo = math.floor(S / Fraction(g)) * Fraction(g)
    N['tenths'][k] = dict(sum=str(Decimal(r)), three=str(Decimal(c.item())), equal=r == c.item(), gap=g, exact_sum_in_gaps_above_lower_neighbour=float((S - lo) / Fraction(g)), three_in_gaps=float((Fraction(3, 10) - lo) / Fraction(g)), lower=str(Decimal(float(lo))), upper=str(Decimal(float(lo + Fraction(g)))))

# 4: overflow
f32 = lambda v: torch.tensor(v, dtype=torch.float32)
N['exp'] = {'88': torch.exp(f32(88.)).item(), '89': s(torch.exp(f32(89.)).item()), 'true89': math.exp(89), 'limits': {k: math.log(torch.finfo(d).max) for k, d in FMT.items()}, 'np710': s(float(np.exp(710.)))}
N['big'] = {}
for i, w in enumerate(('cat', 'dog', 'sat')):
    z = f32([1000., 999., 0.]).requires_grad_(); l = -torch.log((torch.exp(z) / torch.exp(z).sum())[i]); l.backward()
    z2 = f32([1000., 999., 0.]).requires_grad_(); l2 = F.cross_entropy(z2[None], torch.tensor([i])); l2.backward()
    N['big'][w] = dict(naive=s(l.item()), naive_autograd=[s(v) for v in z.grad.tolist()], stable=l2.item(), stable_grad=z2.grad.tolist(), log_softmax=s(-torch.log(torch.softmax(z.detach(), 0))[i].item()))
z = np.array([1000, 999, 0], np.float32); q = np.exp(z) / np.exp(z).sum(); N['big_q'] = [s(float(v)) for v in q]; N['big_q64'] = [s(float(v)) for v in np.exp(z.astype(float)) / np.exp(z.astype(float)).sum()]
N['q_minus_y_sat'] = [s(float(v)) for v in q - np.array([0, 0, 1])]
z = np.array([1000., 999., 0.]); N['shifted'] = dict(e=[float(v) for v in np.exp(z - 1000)], total=float(np.exp(z - 1000).sum()), ln=float(np.log(np.exp(z - 1000).sum())))
for m in (999., 990.): assert abs(m + math.log(sum(math.exp(v - m) for v in z)) - 1000.3132616) < 1e-6           # any m gives the same total

# 5: cancellation
x = f32([10000.1, 10000.2, 10000.3]); sq = x * x; mean = x.mean(); ms = sq.mean()
N['var'] = dict(x=[v.item() for v in x], squares=[v.item() for v in sq], mean=mean.item(), mean_sq=ms.item(), sq_mean=(mean * mean).item(), one=(ms - mean * mean).item(), two=((x - mean) ** 2).mean().item(), dev=[v.item() for v in x - mean], true=float(np.var(np.array([v.item() for v in x], float))), exact_ms=float(np.mean(np.array([v.item() for v in x], float) ** 2)), exact_sm=float(np.mean(np.array([v.item() for v in x], float)) ** 2), gap=up(1e8, torch.float32), sqrt=s(torch.sqrt(ms - mean * mean).item()))
a = f32(1.0001); N['sub1'] = dict(stored=a.item(), result=(a - 1).item(), rel_in=abs(a.item() / 1.0001 - 1), rel_out=abs((a - 1).item() / 1e-4 - 1), log1p=dict(naive=math.log(1 + 1e-10), log1p=math.log1p(1e-10)))

# 6: long sums
def stop(d):
    k = {torch.float16: 10, torch.bfloat16: 7, torch.float32: 23}[d]; v = torch.tensor(2.0 ** (k + 1), dtype=d); assert v + 1 == v and (v - 1) + 1 == v; return v.item()
N['ones_stop'] = {k: stop(FMT[k]) for k in ('fp16', 'bf16', 'fp32')}
L = np.load(os.path.expanduser('~/kb_data/math/world/data/losses_grown_seed0.npy')); n = len(L); marks = sorted({int(round(10 ** e)) for e in np.arange(1, math.log10(n), .125)} | {100, 1000, 10000, 100000, n}); N['losses'] = {}; curves = {}
for k in ('fp16', 'bf16'):
    run = torch.zeros((), dtype=FMT[k]); at, same = {}, 0
    for i, v in enumerate(torch.tensor(L).to(FMT[k]).unbind(), 1):
        new = run + v; same += (new == run).item(); run = new
        if i in marks: at[i] = run.item()
    N['losses'][k] = dict(total=run.item(), mean=run.item() / n, unchanged=same, at={str(m): at[m] for m in (100, 1000, 10000, 100000)}); curves[k] = [[m, round(at[m] / m, 4)] for m in marks]
run = torch.zeros((), dtype=torch.float16); late = moved = 0; steps = set()
for v in torch.tensor(L).half().unbind():
    new = run + v
    if run >= 32768: late += 1; moved += (new != run).item(); steps.add((new - run).item())
    run = new
N['losses']['fp16_after_32768'] = dict(reached_at=n - late, losses=late, moved=moved, steps=sorted(steps))
c = np.cumsum(L); assert c.dtype == np.float32; c64 = np.cumsum(L.astype(float))
N['losses']['fp32'] = dict(total=float(c[-1]), mean=float(c[-1]) / n); N['losses']['exact'] = dict(total=math.fsum(L.tolist()), mean=math.fsum(L.tolist()) / n, at={str(m): float(c64[m - 1]) for m in (100, 1000, 10000, 100000)}, words=n)
curves['true'] = [[m, round(float(c64[m - 1]) / m, 4)] for m in marks]
rng = np.random.default_rng(0); r = [float(np.cumsum(L[rng.permutation(n)])[-1]) for _ in range(20)]; N['orders'] = dict(different=len(set(r)), low=min(r), high=max(r), low_mean=min(r) / n, high_mean=max(r) / n)
g = torch.randn(10 ** 7, generator=torch.Generator().manual_seed(0)); N['threads'] = {}
for k in (1, 2, 4): torch.set_num_threads(k); v = {g.sum().item() for _ in range(5)}; assert len(v) == 1; N['threads'][str(k)] = v.pop()
N['threads']['exact'] = math.fsum(g.double().tolist())
N['half_mean'] = {k: torch.tensor(L).to(FMT[k]).mean().item() for k in ('fp16', 'bf16')}
N['half_sum'] = {k: s(torch.tensor(L).to(FMT[k]).sum().item()) for k in ('fp16', 'bf16')}

# 7: yes-or-no loss
lsg = lambda z_, y: max(z_, 0) - y * z_ + math.log1p(math.exp(-abs(z_)))
Z = f32([30.]); N['yesno'] = dict(sig30=torch.sigmoid(Z).item(), naive=s(-torch.log(1 - torch.sigmoid(Z)).item()), bceloss=F.binary_cross_entropy(torch.sigmoid(Z), f32([0.])).item(), logits=F.binary_cross_entropy_with_logits(Z, f32([0.])).item(), form=lsg(30, 0), other_side=F.binary_cross_entropy(torch.sigmoid(-Z), f32([1.])).item(), two=[lsg(2, 1), lsg(2, 0)], sig_minus={str(v): torch.sigmoid(f32(float(v))).item() for v in (-30, -88, -89)})
v = np.arange(16, 18, .001, dtype=np.float32); N['yesno']['one_from'] = float(v[np.argmax(torch.sigmoid(torch.tensor(v)).numpy() == 1)]); N['yesno']['true_rounds_to_one_from'] = 25 * math.log(2)
n0 = {}
for k, f in dict(sqrt0=lambda v: torch.sqrt(v[0]), sqrt_sum=lambda v: torch.sqrt((v * v).sum()), norm=lambda v: v.norm(), vector_norm=lambda v: torch.linalg.vector_norm(v)).items():
    v = torch.zeros(3, requires_grad=True); f(v).backward(); n0[k] = [s(u) for u in v.grad.tolist()]
N['norm_at_zero'] = n0

# 8: one bad text in a batch of three, the three-word model by hand in 32 bits
W = np.array([[1, 0], [0, 1], [1, -2]], np.float32); X = np.array([[2, 1], [1000, 999], [1, 1]], np.float32); Y = np.eye(3, dtype=np.float32)[[2, 0, 1]]
def step(W):
    z = X @ W.T; e = np.exp(z); q = e / e.sum(1, keepdims=True); return z, e, q, -np.log((q * Y).sum(1)), ((q - Y).T @ X) / 3
o = step(W); W2 = W - np.float32(.1) * o[4]; o2 = step(W2); T = lambda A: [[s(float(v)) for v in r] for r in np.atleast_2d(A)]
N['spread'] = dict(z=T(o[0]), e=T(o[1]), q=T(o[2]), loss=T(o[3])[0], grad=T(o[4]), W_next=T(W2), z_next=T(o2[0]), q_next=T(o2[2]), W_after=T(W2 - np.float32(.1) * o2[4]))

# Build it: the grown model in 16 bits
C = dict(nan=0, inf=0, total_inf=0, over=0, max=0.0, abs=0.0, rel=0.0, text_fail=0); tops = []; per = {k: dict(same=0, worst=0., ties=0) for k in ('fp16', 'bf16')}
for b in grown.batches():
    z64 = grown.scores(torch.float64, b); y = grown.came[b]; top = z64.max(1).values; tops.append(top); d = (grown.scores(torch.float32, b).double() - z64).abs()
    C['abs'] = max(C['abs'], d.max().item()); C['rel'] = max(C['rel'], (d / z64.abs()).max().item()); C['text_fail'] += (d > 1.3e-6 * z64.abs()).any(1).sum().item(); l64 = F.cross_entropy(z64, y, reduction='none')
    for k in per:
        h = grown.scores(FMT[k], b); hd = h.double(); per[k]['same'] += (h.argmax(1) == z64.argmax(1)).sum().item(); per[k]['ties'] += ((hd == hd.max(1, keepdim=True).values).sum(1) > 1).sum().item(); per[k]['worst'] = max(per[k]['worst'], (F.cross_entropy(h, y, reduction='none').double() - l64).abs().max().item())
        if k == 'fp16': e = torch.exp(h); C['total_inf'] += torch.isinf(e.sum(1)).sum().item(); l = -torch.log((e / e.sum(1, keepdim=True))[torch.arange(len(y)), y]); C['nan'] += torch.isnan(l).sum().item(); C['inf'] += torch.isinf(l).sum().item()
tops = torch.cat(tops); C['max'] = tops.max().item(); C['over'] = (tops > math.log(65504)).double().mean().item(); C['median_top'] = tops.median().item()
for k in per: per[k] = dict(same=per[k]['same'] / n, ties=per[k]['ties'] / n, worst=per[k]['worst'])
N['grown'] = dict(C, **per)
H1 = grown.text('girl learned an important'); E_, A_, B_ = grown.TABLES; sc = lambda d: (torch.relu(E_.to(d)[H1].reshape(-1, 128) @ A_.to(d).T) @ B_.to(d).T)[0].double()
a, b = sc(torch.float32), sc(torch.float64); d = (a - b).abs(); r = d / b.abs(); i = r.argmax().item(); j = b.argmax().item()
N['tol_text'] = dict(fail=int((r > 1.3e-6).sum()), worst=[grown.VOCAB[i], a[i].item(), b[i].item(), d[i].item(), r[i].item()], top=[grown.VOCAB[j], a[j].item(), b[j].item(), d[j].item(), r[j].item()])
p_ = torch.relu(E_.double()[H1].reshape(-1, 128) @ A_.double().T)[0] * B_.double()[i]; N['tol_text']['parts_abs_sum'] = p_.abs().sum().item(); assert abs(p_.sum().item() - b[i].item()) < 1e-12

# the size of the nudge: sat's weight for dogs, then 400 random weights of the grown model, from 20 texts
def sweep(loss, true, dt, exps):
    out = []
    for k in exps: h = dt(10.0 ** k); out.append([round(float(k), 3), float(abs((loss(h) - loss(-h)) / (dt(2) * h) / true - 1))])
    return out
true = 1 / (math.exp(2) + math.e + 1) - 1; N['nudge'] = dict(true=true, cube_root={k: float(np.finfo(k).eps) ** (1 / 3) for k in ('float32', 'float64')}); curves['nudge'] = {}
def tiny(dt):
    def f(h): z = np.array([2, 1, 2 + (dt(-2) + h)], dtype=dt); m = z.max(); return (m - z[2]) + np.log(np.exp(z - m).sum())
    return f
for dt, lo in ((np.float32, -7.75), (np.float64, -10)): curves['nudge'][dt.__name__] = sweep(tiny(dt), true, dt, np.arange(-1, lo - .01, -.25))
EA, WA, WB = (t.numpy() for t in grown.TABLES); rng = np.random.default_rng(0); ex = np.arange(-.5, -6.1, -.25); rows = {np.float32: [], np.float64: []}; slopes, sizes = [], []; texts = rng.choice(len(grown.heard), 20, replace=False)
for t in texts:
    hv, came = grown.heard[t].numpy(), int(grown.came[t]); h_ = np.maximum(WA.astype(float) @ EA.astype(float)[hv].reshape(-1), 0); z = WB.astype(float) @ h_; q = np.exp(z - z.max()); q /= q.sum()
    G = np.outer(q - np.eye(len(q))[came], h_); cand = np.argwhere(np.abs(G) > .01); pick = cand[rng.choice(len(cand), min(20, len(cand)), replace=False)]
    slopes += [abs(G[r, k]) for r, k in pick]; loss_ = math.log(np.exp(z - z.max()).sum()) + z.max() - z[came]; sizes += [abs(loss_)] * len(pick)
    for dt in rows:
        w2 = WB.astype(dt); hd = np.maximum(WA.astype(dt) @ EA.astype(dt)[hv].reshape(-1), 0); z0 = w2 @ hd
        for r, k in pick:
            def nudged(h): w = w2[r].copy(); w[k] += h; z = z0.copy(); z[r] = w @ hd; m = z.max(); return (m - z[came]) + np.log(np.exp(z - m).sum())
            rows[dt].append([v for _, v in sweep(nudged, G[r, k], dt, ex)])
best = {dt.__name__: dict(exps=ex.tolist(), median=np.median(A, 0).tolist(), weights=len(A), texts=len(texts)) for dt, A in rows.items()}
N['nudge']['grown'] = best
slopes, err5 = np.array(slopes), np.array(rows[np.float32])[:, int(np.argmin(abs(ex + 5)))]; cut3 = np.quantile(slopes, [1 / 3, 2 / 3])
N['nudge']['by_slope'] = dict(median_slope=float(np.median(slopes)), median_loss=float(np.median(sizes)), error_by_third=[float(np.median(err5[m])) for m in (slopes <= cut3[0], (slopes > cut3[0]) & (slopes <= cut3[1]), slopes > cut3[1])], slope_by_third=[float(np.median(slopes[m])) for m in (slopes <= cut3[0], (slopes > cut3[0]) & (slopes <= cut3[1]), slopes > cut3[1])])
# to_format of build_it.py against PyTorch and NumPy from fp64 inputs: PyTorch rounds twice (fp64, fp32, fp16)
ns = {}; exec(re.split(r'# --- \d+\n', open(H + '/build_it.py').read())[1].split('print(')[0], ns); rng = np.random.default_rng(0); x_ = rng.normal(size=100_000) * 10.0 ** rng.integers(-9, 6, 100_000)
with np.errstate(over='ignore'): m_ = ns['to_format'](x_, 5, 10); t_ = torch.tensor(x_).half().double().numpy(); N['from_fp64'] = dict(torch_differs=int((m_ != t_).sum()), numpy_differs=int((m_ != x_.astype(np.float16)).sum()), torch_is_via_fp32=bool((t_ == x_.astype(np.float32).astype(np.float16)).all()))

# the part's combined problem: the loss of (3, 2, 0) for cat, every result rounded to the toy
e = [toy(math.exp(v)) for v in (3, 2, 0)]; st = [toy(math.exp(v - 3)) for v in (3, 2, 0)]; tot = toy(toy(st[0] + st[1]) + st[2])
N['combined'] = dict(naive_e=[s(v) for v in e], true_e=[math.exp(v) for v in (3, 2, 0)], stable_true=[math.exp(v - 3) for v in (3, 2, 0)], stable=st, first=toy(st[0] + st[1]), total=tot, ln=math.log(tot), loss=toy(math.log(tot)), true=math.log(sum(math.exp(v - 3) for v in (3, 2, 0))), true_stored=toy(math.log(sum(math.exp(v - 3) for v in (3, 2, 0)))))
b_ = json.load(open(H + '/inputs/out_b.json')); N['smol'] = dict(lost=b_['lost_updates'], median=b_['weights_abs_median'])
# where anomaly detection stops on the naive loss
import warnings; warnings.filterwarnings('ignore'); N['anomaly'] = {}
for i, w in enumerate(('cat', 'dog', 'sat')):
    z = f32([1000., 999., 0.]).requires_grad_()
    try:
        with torch.autograd.detect_anomaly(): (-torch.log((torch.exp(z) / torch.exp(z).sum())[i])).backward()
    except RuntimeError as err: N['anomaly'][w] = re.search(r"'(\w+)'", str(err))[1]
x_ = torch.tensor([2., 2., 2.], requires_grad=True); s0 = x_.var(correction=0).sqrt(); s0.backward(); N['std222'] = dict(forward=s0.item(), grad=[s(v) for v in x_.grad.tolist()])
try:
    with torch.autograd.detect_anomaly(): x_ = torch.tensor([2., 2., 2.], requires_grad=True); x_.var(correction=0).sqrt().backward()
except RuntimeError as err: N['std222']['name'] = re.search(r"'(\w+)'", str(err))[1]
x_ = torch.tensor([1., 2., 6.], requires_grad=True); x_.var(correction=0).backward(); N['var126_slope'] = x_.grad.tolist()
v_ = f32([10000.1, 10000.2, 10000.3]); N['var']['torch'] = v_.var().item(); N['var']['torch0'] = v_.var(correction=0).item()
N['bf16_scores_loss'] = F.cross_entropy(f32([1000., 999., 0.]).bfloat16().float()[None], torch.tensor([0])).item(); N['fp16_edge'] = [s(v) for v in f32([65519, 65520, 4e-8, 2.9e-8]).half().tolist()]
N['toy']['edge'] = [s(float(toy(v))) for v in (14.5, 15)]; N['nudge_len'] = float(((np.float32(-2) + np.float32(1e-5)) - np.float32(-2)) / np.float32(1e-5) - 1); N['yes_minus30'] = math.log1p(math.exp(-30))
from torch.testing._comparison import default_tolerances
N['rtol_in_eps'] = {str(d)[6:]: default_tolerances(d)[0] / torch.finfo(d).eps for d in (torch.float32, torch.bfloat16, torch.float16, torch.float64)}
json.dump(N, open(H + '/out/numbers.json', 'w'), indent=1)
open(H + '/parts/20_js_fl_data.js', 'w').write('// generated by src/compute.py: running averages of the held-out losses, and the nudge sweep\nwindow.FLD=' + json.dumps(curves, separators=(',', ':')) + ';\n')
