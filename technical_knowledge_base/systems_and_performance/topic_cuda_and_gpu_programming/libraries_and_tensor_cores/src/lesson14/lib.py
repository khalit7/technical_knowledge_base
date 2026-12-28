"""What PyTorch's @ launches: by number type, by size, by shape; many dimensions; a layer with a bias. clock: how fast the card ticks meanwhile. usage: python lib.py types|sizes|batch|bias|clock"""
import sys, warnings; warnings.filterwarnings('ignore')
import torch.nn.functional as F
from tb import *
f32, b16, f16, f8 = torch.float32, torch.bfloat16, torch.float16, torch.float8_e4m3fn; what = sys.argv[1]; big = 4096
short = lambda k: re.sub(r'cutlass::Kernel2<(.*)>', r'\1', re.sub(r'cublasLt::splitKreduce_kernel.*', 'splitKreduce_kernel', re.sub(r'gemmSN_NN_kernel.*', 'gemmSN_NN_kernel', re.sub(r'std::.*gemvx::kernel.*', 'gemvx', k))))
def show(name, go, say=''): print(f'{name} | {middle(go):.1f} | {say}' + ' ; '.join(map(short, kernels(go))), flush=True)
if what == 'types':
    A, W = rnd(big, big), rnd(big, big, seed=2); right = (A[:1000].double() @ W.double()); one = torch.ones(1, device=d)
    err = lambda y: f'difference from 64 bit: usual {(y[:1000].double() - right).abs().median():.1e} largest {(y[:1000].double() - right).abs().max():.1e} | '
    print(f'usual size of a result {right.abs().median():.1f}, largest {right.abs().max():.1f}')
    show('float32', lambda: A @ W, err(A @ W)); torch.backends.cuda.matmul.allow_tf32 = True; show('TF32', lambda: A @ W, err(A @ W)); torch.backends.cuda.matmul.allow_tf32 = False
    for n, t in (('float16', f16), ('bfloat16', b16)): a, w = A.to(t), W.to(t); show(n, lambda: a @ w, err(a @ w))
    a, w = A.to(f8), W.to(f8).t().contiguous().t(); g = lambda: torch._scaled_mm(a, w, one, one, out_dtype=b16); show('FP8', g, err(g()))
    p, q = torch.tensor([1.23, .57, 2.9]), torch.tensor([.71, -1.36, .44])
    for t in (f32, b16, f8): print('paper', t, [round(v, 4) for v in p.to(t).float().tolist()], [round(v, 4) for v in q.to(t).float().tolist()], round(float((p.to(t).double() * q.to(t).double()).sum()), 4))
if what == 'sizes':
    for s in ((512, 256, 1024), (8, 4096, 4096), (1024, 1024, 1024), (4096, 4096, 4096), (4096, 4096, 4095), (4096, 4096, 4104), (4095, 4096, 4096), (4096, 4095, 4096), (1024, 16384, 1024)):
        for t in (f32, b16): a, w = rnd(*s[:2], dt=t), rnd(*s[1:], seed=2, dt=t); show(f'{s} {str(t)[6:]}', lambda: a @ w)
if what == 'batch':
    x, w = rnd(8, 512, big), rnd(big, big, seed=2); one = x.view(big, big); own = w.expand(8, big, big).contiguous(); assert torch.equal((x @ w).view(big, big), one @ w)
    show('(8, 512, 4096) @ (4096, 4096)', lambda: x @ w); show('(4096, 4096) @ (4096, 4096)', lambda: one @ w); show('(8, 512, 4096) @ (8, 4096, 4096)', lambda: x @ own)
    y = rnd(512, 8, big).transpose(0, 1); assert not y.is_contiguous(); show('(512, 8, 4096).transpose(0, 1) @ (4096, 4096)', lambda: y @ w); show('transposed, contiguous() first', lambda: y.contiguous() @ w); v = w.clone().requires_grad_(); show('transposed, w requires grad', lambda: y @ v)
    with torch.no_grad(): show('transposed, w requires grad, under no_grad', lambda: y @ v)
    for n in (65535, 65536, 131071): u = rnd(n, 4, 4); print(f'{n} products of 4 x 4: {len(kernels(lambda: u @ u))} launches')
if what == 'bias':
    for t in (f32, b16):
        for R, K, N in ((4096, 4096, 4096), (8192, 4096, 14336)):
            x, w, b = rnd(R, K, dt=t), rnd(N, K, seed=2, dt=t), rnd(N, seed=3, dt=t); say = f'{os.environ.get("CUBLASLT_WORKSPACE_SIZE", "default")} {str(t)[6:]} {(R, K, N)} '
            show(say + 'x @ w.t()', lambda: x @ w.t()); show(say + 'x @ w.t() + b', lambda: x @ w.t() + b); show(say + 'F.linear', lambda: F.linear(x, w, b)); show(say + 'F.gelu(F.linear)', lambda: F.gelu(F.linear(x, w, b))); show(say + '_addmm_activation', lambda: torch._addmm_activation(b, x, w.t(), use_gelu=True))
if what == 'clock':
    import ctypes, time; N = ctypes.CDLL('libnvidia-ml.so.1'); N.nvmlInit_v2(); D = ctypes.c_void_p(); i = torch.cuda.get_device_properties(0); assert N.nvmlDeviceGetHandleByPciBusId_v2(f'{i.pci_domain_id:08x}:{i.pci_bus_id:02x}:{i.pci_device_id:02x}.0'.encode(), ctypes.byref(D)) == 0
    def rd(f, *a): v = ctypes.c_ulonglong(0); f(D, *a, ctypes.byref(v)); return v.value
    def loop(name, go):
        f, w, t, why, t0 = [], [], [], 0, time.time()
        while time.time() - t0 < 2:
            torch.cuda.synchronize(); a = time.time(); [go() for _ in range(20)]; torch.cuda.synchronize(); b = time.time()
            if b - t0 > .5: [go() for _ in range(20)]; f.append(rd(N.nvmlDeviceGetClockInfo, 1)); w.append(rd(N.nvmlDeviceGetPowerUsage) // 1000); why |= rd(N.nvmlDeviceGetCurrentClocksEventReasons); t.append((b - a) / 20 * 1e6)
        m = lambda v: sorted(v)[len(v) // 2]; print(f'{name} | {m(f)} MHz ({min(f)} to {max(f)}) | {m(w)} W | power limit named by the driver: {"yes" if why & 4 else "no"} | {m(t):.0f} us', flush=True)
    A, W = rnd(big, big), rnd(big, big, seed=2); a, w = A.to(b16), W.to(b16); p, q = A.to(f8), W.to(f8).t().contiguous().t(); one = torch.ones(1, device=d)
    loop('float32', lambda: A @ W); loop('bfloat16', lambda: a @ w); loop('FP8', lambda: torch._scaled_mm(p, q, one, one, out_dtype=b16)); torch.backends.cuda.matmul.allow_tf32 = True; loop('TF32', lambda: A @ W)
