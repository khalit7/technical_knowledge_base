"""Measurements of lesson 15 on one graphics card, in parts of under 100 s; each writes its key into card.json.
usage: python -B lesson15/on_card.py <part>     parts: programs, names, reasons, times, model, packed, compile, extra, flexcost, round2, blocks
Needs ../../src/model and ../../src/world on PYTHONPATH and the lock (ptw.use_card)."""
import gc, json, os, statistics, subprocess, sys, time, warnings
import ptw
H = os.path.dirname(os.path.abspath(__file__)); part = sys.argv[1]; sys.path.insert(0, H + '/code')
dev = ptw.use_card()
def save(key, v):
    import torch
    p = H + '/card.json'; d = json.load(open(p)) if os.path.exists(p) else {}; d[key] = v; d['env'] = {'torch': torch.__version__, **d.get('env', {})}
    if torch.cuda.is_initialized(): d['env'].update(card=torch.cuda.get_device_name(0), capability=list(torch.cuda.get_device_capability(0)))
    json.dump(d, open(p, 'w'), indent=1); print(key, json.dumps(v)[:6000], flush=True)
if part == 'programs':                   # stderr is kept: PyTorch gives the reasons there
    out = {}
    for f in ('puzzle', 'only_flash', 'packed', 'varlen'):
        r = subprocess.run([sys.executable, '-B', f'{H}/code/{f}.py'], capture_output=True, text=True); out[f] = {'out': r.stdout.rstrip(), 'err': ptw.scrub(r.stderr.rstrip())}
    save('programs', out); sys.exit()
if part in ('compile', 'blocks'):                    # an empty folder for compiled kernels, so that the first call is a real first call
    import tempfile; tmp = tempfile.TemporaryDirectory(); os.environ['TORCHINDUCTOR_CACHE_DIR'] = tmp.name
import torch, torch.nn.functional as F
from torch.nn.attention import SDPBackend as S, sdpa_kernel
from seen import kernel
f32, b16, f16, f64 = torch.float32, torch.bfloat16, torch.float16, torch.float64; att = F.scaled_dot_product_attention; Bool = torch.bool
def qkv(B=2, H=8, T=1024, D=64, dt=b16, grad=False): torch.manual_seed(0); return [torch.randn(B, H, T, D, device=dev, dtype=dt).requires_grad_(grad) for _ in range(3)]
tri = lambda T: torch.ones(T, T, dtype=Bool, device=dev).tril()
as_float = lambda m, dt: torch.zeros(m.shape, device=dev, dtype=dt).masked_fill(~m, float('-inf'))
short = lambda n: n.replace('aten::_scaled_dot_product_', '') if n else n
def name(call):
    try: return short(kernel(call))
    except Exception as e: return 'error: ' + str(e).split('\n')[0]
def names_in(f):                         # every attention kernel of a longer call, with its count
    from torch.profiler import ProfilerActivity, profile
    with profile(activities=[ProfilerActivity.CPU]) as p: f()
    return {short(r.key): r.count for r in p.key_averages() if r.key.startswith('aten::_scaled_dot_product')}
def clean(): gc.collect(); torch.cuda.empty_cache()
def rounds(arms, n, k=6):                # arms take turns; the first round does not count
    t = {a: [] for a in arms}
    for i in range(k):
        for a, f in arms.items():
            torch.cuda.synchronize(); s = time.perf_counter()
            for _ in range(n): f()
            torch.cuda.synchronize()
            if i: t[a].append(1e3 * (time.perf_counter() - s) / n)
    return {a: [round(x, 4) for x in (statistics.median(v), min(v), max(v))] for a, v in t.items()}
def memory(f):                           # f() returns the result of forward and a function for the way back
    clean(); a = torch.cuda.memory_allocated(); torch.cuda.reset_peak_memory_stats(); y, back = f(); kept = torch.cuda.memory_allocated() - a; p1 = torch.cuda.max_memory_allocated() - a; back(y); p = torch.cuda.max_memory_allocated() - a; del y; return {'kept after forward, result included': kept, 'peak of forward': p1, 'peak': p}

if part == 'names':
    out = {}; T = 1024
    for dt in (f32, b16, f16, f64):
        q, k, v = qkv(dt=dt); m = tri(T); r = {}
        r['no mask'] = name(lambda: att(q, k, v)); r['is_causal'] = name(lambda: att(q, k, v, is_causal=True)); r['bool mask'] = name(lambda: att(q, k, v, attn_mask=m)); r['float mask'] = name(lambda: att(q, k, v, attn_mask=as_float(m, dt)))
        r['bool mask, all True'] = name(lambda: att(q, k, v, attn_mask=torch.ones(T, T, dtype=Bool, device=dev))); r['bool mask for each window (2, 1, T, T)'] = name(lambda: att(q, k, v, attn_mask=m.expand(2, 1, T, T)))
        r['is_causal, dropout 0.1'] = name(lambda: att(q, k, v, is_causal=True, dropout_p=.1)); r['bool mask, dropout 0.1'] = name(lambda: att(q, k, v, attn_mask=m, dropout_p=.1))
        r['is_causal and mask'] = name(lambda: att(q, k, v, attn_mask=m, is_causal=True)); r['fewer key heads (2 of 8), enable_gqa'] = name(lambda: att(q, k[:, :2], v[:, :2], is_causal=True, enable_gqa=True))
        q, k, v = qkv(dt=dt, grad=True); r['is_causal, slopes wanted'] = name(lambda: att(q, k, v, is_causal=True)); r['bool mask, slopes wanted'] = name(lambda: att(q, k, v, attn_mask=m))
        for t in (1, 2, 16, 64, 256): a = qkv(T=t, dt=dt); r[f'is_causal, T {t}'] = name(lambda: att(*a, is_causal=True)); r[f'bool mask, T {t}'] = name(lambda: att(*a, attn_mask=tri(t)))
        for d in (4, 12, 32, 50, 128, 256, 264, 512): a = qkv(T=64, D=d, dt=dt); r[f'is_causal, {d} numbers a head'] = name(lambda: att(*a, is_causal=True)); r[f'bool mask, {d} numbers a head'] = name(lambda: att(*a, attn_mask=tri(64)))
        a = [x[:, 0] for x in qkv(dt=dt)]; r['three dimensions (2, T, 64)'] = name(lambda: att(*a, is_causal=True))
        out[str(dt)[6:]] = r
    q, k, v = qkv(dt=f32)
    with torch.autocast('cuda', dtype=b16): out['float32 given, inside autocast bfloat16'] = {'is_causal': name(lambda: att(q, k, v, is_causal=True)), 'bool mask': name(lambda: att(q, k, v, attn_mask=tri(T)))}
    save('names', out)
    R = {}                               # how far from the exact answer: each kernel against 64-bit numbers
    for T in (256, 1024, 4096):
        q, k, v = qkv(B=1, T=T); m = tri(T)
        with sdpa_kernel(S.MATH): y = att(q.double(), k.double(), v.double(), is_causal=True)
        far = lambda b, **kw: (lambda z: [(z.double() - y).abs().max().item(), (z.double() - y).abs().mean().item()])(b(**kw))
        def using(b):
            def f(**kw):
                with sdpa_kernel(b): return att(q, k, v, **kw)
            return f
        R[T] = {'largest number': y.abs().max().item(), 'flash': far(using(S.FLASH_ATTENTION), is_causal=True), 'efficient': far(using(S.EFFICIENT_ATTENTION), is_causal=True), 'efficient, mask': far(using(S.EFFICIENT_ATTENTION), attn_mask=m), 'math': far(using(S.MATH), is_causal=True), 'the exact answer in bfloat16': [(y.to(b16).double() - y).abs().max().item(), (y.to(b16).double() - y).abs().mean().item()]}; del y
    save('distance', R)
elif part == 'reasons':
    out = {}; m = tri(64)
    cases = {'flash, float32': (S.FLASH_ATTENTION, f32, 64, dict(is_causal=True)), 'flash, mask': (S.FLASH_ATTENTION, b16, 64, dict(attn_mask=m)), 'flash, 512 a head': (S.FLASH_ATTENTION, b16, 512, dict(is_causal=True)), 'flash, 12 a head': (S.FLASH_ATTENTION, b16, 12, dict(is_causal=True)),
             'efficient, float64': (S.EFFICIENT_ATTENTION, f64, 64, dict(is_causal=True)), 'efficient, mask, 50 a head': (S.EFFICIENT_ATTENTION, b16, 50, dict(attn_mask=m)), 'efficient, float32, 50 a head': (S.EFFICIENT_ATTENTION, f32, 50, dict(is_causal=True)), 'cudnn, bf16': (S.CUDNN_ATTENTION, b16, 64, dict(is_causal=True)), 'cudnn, bf16 mask': (S.CUDNN_ATTENTION, b16, 64, dict(attn_mask=m)), 'math, bf16': (S.MATH, b16, 64, dict(is_causal=True)), 'both given': (None, b16, 64, dict(attn_mask=m, is_causal=True))}
    for n, (b, dt, d, kw) in cases.items():
        q, k, v = qkv(T=64, D=d, dt=dt)
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            try:
                with sdpa_kernel(b if b is not None else [S.FLASH_ATTENTION, S.EFFICIENT_ATTENTION, S.MATH]): r = short(kernel(lambda: att(q, k, v, **kw)))
            except Exception as e: r = 'error: ' + ptw.scrub(str(e))
        out[n] = {'result': r, 'warnings': [ptw.scrub(str(x.message)) for x in w]}
    from torch.nn.attention import _cur_sdpa_kernel_backends as cur, list_flash_attention_impls
    save('reasons', out); save('order', {'order': [str(x) for x in cur(with_priority=True)], 'cudnn version': torch.backends.cudnn.version(), 'impls': list_flash_attention_impls()})
elif part == 'times':
    old = json.load(open(H + '/card.json')).get('times', {}) if os.path.exists(H + '/card.json') else {}
    for T, n in ((256, 100), (1024, 40), (4096, 6), (8192, 2)):
        q, k, v = qkv(T=T, grad=True); q32, k32, v32 = qkv(T=T, dt=f32, grad=True); g = torch.randn_like(q); g32 = g.float(); m = tri(T); m2 = m.expand(2, 1, T, T).clone(); mf = as_float(m, b16)
        def fused(b, a=(q, k, v), **kw):
            def f():
                with sdpa_kernel(b): return att(*a, **kw)
            return f
        def hand():
            s = (q @ k.transpose(2, 3) / 8.).masked_fill(~m, float('-inf')).softmax(-1); return s @ v
        A = {'flash, is_causal': fused(S.FLASH_ATTENTION, is_causal=True), 'flash, no mask': fused(S.FLASH_ATTENTION), 'efficient, is_causal': fused(S.EFFICIENT_ATTENTION, is_causal=True), 'efficient, no mask': fused(S.EFFICIENT_ATTENTION), 'efficient, bool mask': fused(S.EFFICIENT_ATTENTION, attn_mask=m), 'efficient, bool mask for each window': fused(S.EFFICIENT_ATTENTION, attn_mask=m2), 'efficient, float mask': fused(S.EFFICIENT_ATTENTION, attn_mask=mf), 'efficient, float32, is_causal': fused(S.EFFICIENT_ATTENTION, (q32, k32, v32), is_causal=True), 'math, is_causal': fused(S.MATH, is_causal=True), 'by hand': hand}
        def back(f, a):
            G = g32 if a[0].dtype == f32 else g; return lambda: torch.autograd.grad(f(), a, G)
        own = lambda name: (q32, k32, v32) if 'float32' in name else (q, k, v)
        def quiet(f):
            def h():
                with torch.no_grad(): f()
            return h
        mem = {}
        for a, f in A.items(): mem[a] = memory(lambda: (f(), lambda y: torch.autograd.grad(y, own(a), g32 if 'float32' in a else g)))
        clean(); slow = ('math, is_causal', 'by hand'); fast = {a: f for a, f in A.items() if a not in slow}
        old[str(T)] = {'calls in a round': n, 'bytes of the bool mask': m.numel(), 'forward': rounds({a: quiet(f) for a, f in A.items()}, n), 'forward and backward': rounds({a: back(f, own(a)) for a, f in A.items()}, n), 'memory': mem}
        del q, k, v, q32, k32, v32, g, g32, m, m2, mf, A, fast; clean()
    save('times', old)
elif part == 'model':                    # a whole training step: the same GPT, the rule as a word or as a tensor
    import model as M
    from types import SimpleNamespace
    cfg = M.GPTConfig(block_size=1024, d_model=512, n_head=8, n_layer=6, batch_size=8); real = F.scaled_dot_product_attention; rule = tri(1024); out = {'parameters': None}
    way = {'mode': 'word'}; seen = []
    def swap(q, k, v, is_causal=False):
        if way['mode'] == 'word': return real(q, k, v, is_causal=True)
        return real(q, k, v, attn_mask=way['mask'])
    M.F = SimpleNamespace(scaled_dot_product_attention=swap, softmax=F.softmax, gelu=F.gelu, cross_entropy=F.cross_entropy)
    x, y = M.get_batch(cfg, 0, dev); mask = {'tensor': rule.expand(8, 1, 1024, 1024).clone(), 'one 16-bit table': as_float(rule, b16)}; nets = {}
    for w in ('word', *mask): net = M.make_model(cfg, dev); nets[w] = (net, torch.optim.AdamW(net.parameters(), lr=6e-4, fused=True))
    out['parameters'] = M.n_params(nets['word'][0])
    def step(w, dt):
        way['mode'] = w; way['mask'] = mask.get(w); net, opt = nets[w]
        with torch.autocast('cuda', dtype=b16, enabled=dt == 'bf16'): loss = net(x, y)[1]
        loss.backward(); opt.step(); opt.zero_grad(); return loss.detach()
    for dt in ('bf16', 'f32'):
        if dt == 'f32': mask['one 16-bit table'] = None; nets.pop('one 16-bit table')
        L = {w: [step(w, dt).item() for _ in range(5)] for w in nets}; out[dt] = {'ms a step': rounds({w: (lambda w=w: step(w, dt)) for w in nets}, 5), 'losses of the first 5 steps': L}
        P = {}
        for w in nets: torch.cuda.reset_peak_memory_stats(); a = torch.cuda.memory_allocated(); step(w, dt); P[w] = torch.cuda.max_memory_allocated() - a
        out[dt]['peak above what stays'] = P; out[dt]['kernels in a step'] = {w: names_in(lambda: step(w, dt)) for w in nets}
    save('model', out)
elif part == 'packed':
    from torch.nn.attention.flex_attention import create_block_mask, flex_attention
    from torch.nn.attention.varlen import varlen_attn
    T = 4096; pars = [len(p) + 1 for p in ptw.book()[0].split('\n') if p]; which = sys.argv[2] if len(sys.argv) > 2 else 'paragraphs'
    def pack():                          # paragraphs of the book, one after the other; the last of a window is cut
        rows, i = [], 0
        for _ in range(2):
            row = []
            while sum(row) < T: row.append(min(pars[i], T - sum(row))); i += 1
            rows.append(row)
        return rows
    rows = pack() if which == 'paragraphs' else [[900, 1500, 400, 1296], [2100, 700, 1296]]
    text = torch.stack([torch.repeat_interleave(torch.arange(len(r)), torch.tensor(r)) for r in rows]).to(dev); place = torch.arange(T, device=dev)
    def rule(b, h, q_place, k_place): return (text[b, q_place] == text[b, k_place]) & (q_place >= k_place)
    make_blocks = lambda: create_block_mask(rule, 2, None, T, T, device=dev)
    make_tensor = lambda: ((text[:, :, None] == text[:, None, :]) & (place[:, None] >= place))[:, None]
    torch.cuda.synchronize(); s = time.perf_counter(); blocks = make_blocks(); torch.cuda.synchronize(); first_blocks = time.perf_counter() - s
    m = make_tensor(); q, k, v = qkv(T=T, grad=True); g = torch.randn_like(q); flex = torch.compile(flex_attention); s = time.perf_counter(); y = flex(q, k, v, block_mask=blocks); torch.cuda.synchronize(); c1 = time.perf_counter() - s; s = time.perf_counter(); torch.autograd.grad(y, (q, k, v), g); torch.cuda.synchronize(); c2 = time.perf_counter() - s
    flat = lambda x: x.transpose(1, 2).reshape(2 * T, 8, 64); L = [n for r in rows for n in r]; cu = torch.tensor([0] + L, device=dev).cumsum(0).int(); mx = max(L)
    def vl(): return varlen_attn(flat(q), flat(k), flat(v), cu, cu, mx, mx, window_size=(-1, 0)).reshape(2, T, 8, 64).transpose(1, 2)
    A = {'one text (no borders), flash, is_causal': lambda: att(q, k, v, is_causal=True), 'mask tensor': lambda: att(q, k, v, attn_mask=m), 'flex, block mask': lambda: flex(q, k, v, block_mask=blocks)}
    try: vl(); A['varlen'] = vl; V = 'ran'
    except Exception as e: V = 'error: ' + ptw.scrub(str(e))
    with sdpa_kernel(S.MATH): ref = att(q.double(), k.double(), v.double(), attn_mask=m).detach()
    far = {a: (f().double() - ref).abs().max().item() for a, f in A.items()}; del ref
    def quiet(f):
        def h():
            with torch.no_grad(): f()
        return h
    quiet(A['flex, block mask'])()
    res = {'lengths': rows, 'tiles (all, mixed, full)': [2 * 32 * 32, blocks.kv_num_blocks.sum().item(), blocks.full_kv_num_blocks.sum().item()], 'pairs allowed': m.sum().item(), 'kernels': {a: name(f) for a, f in A.items()}, 'varlen': V, 'bytes of the mask': m.numel(), 'bytes of the block mask': ptw.count_bytes([t for t in blocks.as_tuple() if isinstance(t, torch.Tensor)]),
           'first call: forward, backward, in s': [c1, c2], 'first block mask, in s': first_blocks, 'far from the exact answer': far, 'forward': rounds({a: quiet(f) for a, f in A.items()}, 8), 'forward and backward': rounds({a: (lambda f=f: torch.autograd.grad(f(), (q, k, v), g)) for a, f in A.items()}, 6), 'make the mask, ms': rounds({'tensor': make_tensor, 'block mask': make_blocks}, 5),
           'memory': {a: memory(lambda: (f(), lambda y: torch.autograd.grad(y, (q, k, v), g))) for a, f in A.items()}}
    # other texts in the next batch: the same function with another tensor and another block mask; is a new kernel written?
    from torch._dynamo.utils import counters
    before = counters['stats']['unique_graphs']; text2 = torch.stack([torch.repeat_interleave(torch.arange(4), torch.tensor(r)) for r in ([1100, 996, 700, 1300], [500, 1700, 1000, 896])]).to(dev)
    def new_rule(text):
        def f(b, h, q_place, k_place): return (text[b, q_place] == text[b, k_place]) & (q_place >= k_place)
        return f
    N = []
    for t in (text, text2, text):
        bm = create_block_mask(new_rule(t), 2, None, T, T, device=dev); torch.cuda.synchronize(); s = time.perf_counter()
        with torch.no_grad(): flex(q, k, v, block_mask=bm)
        torch.cuda.synchronize(); N.append([1e3 * (time.perf_counter() - s), counters['stats']['unique_graphs'] - before])
    res['new texts: ms of the call, graphs captured since'] = N
    save('packed ' + which, res)
elif part == 'compile':
    from torch.nn.attention.flex_attention import create_block_mask, flex_attention
    T = 4096; text = torch.repeat_interleave(torch.arange(4), torch.tensor([900, 1500, 400, 1296])).to(dev); q, k, v = qkv(T=T, grad=True); g = torch.randn_like(q)
    def rule(b, h, q_place, k_place): return (text[q_place] == text[k_place]) & (q_place >= k_place)
    bm = create_block_mask(rule, None, None, T, T, device=dev); flex = torch.compile(flex_attention); out = []
    for _ in range(3):
        torch.cuda.synchronize(); s = time.perf_counter(); y = flex(q, k, v, block_mask=bm); torch.cuda.synchronize(); a = time.perf_counter(); torch.autograd.grad(y, (q, k, v), g); torch.cuda.synchronize(); out.append([a - s, time.perf_counter() - a])
    save('compile', {'empty cache: seconds of calls 1 to 3, forward and back': out})
elif part == 'extra':                    # layout, order, sharing one table, rows that see nothing
    out = {'layout': {}}; T = 1024; m = tri(T); turned = torch.ones(T, T, dtype=Bool, device=dev).triu().t()
    for dt in (b16, f16, f32, f64):
        q, k, v = qkv(dt=dt); qt = q.transpose(2, 3).contiguous().transpose(2, 3); wide = torch.ones(T, 1, dtype=Bool, device=dev).expand(T, T); r = {}
        r['mask turned with .t()'] = name(lambda: att(q, k, v, attn_mask=turned)); r['the same, .contiguous()'] = name(lambda: att(q, k, v, attn_mask=turned.contiguous())); r['mask (T, 1) expanded'] = name(lambda: att(q, k, v, attn_mask=wide)); r['the same mask, .contiguous()'] = name(lambda: att(q, k, v, attn_mask=wide.contiguous()))
        r['queries not in one piece, is_causal'] = name(lambda: att(qt, k, v, is_causal=True)); r['the same queries, .contiguous()'] = name(lambda: att(qt.contiguous(), k, v, is_causal=True))
        for d in (50, 512): a = qkv(D=d, dt=dt); r[f'is_causal, {d} a head, 1024 places'] = name(lambda: att(*a, is_causal=True)); r[f'bool mask, {d} a head, 1024 places'] = name(lambda: att(*a, attn_mask=m))
        out['layout'][str(dt)[6:]] = r
    assert torch.equal(turned, m); q, k, v = qkv()
    def allow(b, pr=False, **kw):
        with sdpa_kernel(b, set_priority=pr): return name(lambda: att(q, k, v, **kw))
    C = S.CUDNN_ATTENTION; out['order'] = {'cudnn and flash, mask': allow([C, S.FLASH_ATTENTION], attn_mask=m), 'cudnn and flash, is_causal': allow([C, S.FLASH_ATTENTION], is_causal=True), 'cudnn first by set_priority, is_causal': allow([C, S.FLASH_ATTENTION], True, is_causal=True)}
    q, k, v = qkv(grad=True)
    with sdpa_kernel(S.FLASH_ATTENTION): y = att(q, k, v, is_causal=True)
    out['backward outside the with'] = names_in(lambda: y.sum().backward())
    H_ = {}
    for t in (4096, 4088, 4090):         # three calls share one table: bytes kept beyond is_causal, for each call
        q, k, v = qkv(T=t, grad=True); q32, k32, v32 = qkv(T=t, dt=f32, grad=True); m = tri(t); M_ = {'bool': m, '16-bit': as_float(m, b16)}; r = {}
        def kept(f): clean(); a = torch.cuda.memory_allocated(); ys = [f() for _ in range(3)]; return (torch.cuda.memory_allocated() - a) / 3
        with sdpa_kernel(S.EFFICIENT_ATTENTION):
            base = kept(lambda: att(q, k, v, is_causal=True))
            for a, x in M_.items(): r[a] = kept(lambda: att(q, k, v, attn_mask=x)) - base
            with torch.autocast('cuda', dtype=b16):
                base = kept(lambda: att(q32, k32, v32, is_causal=True)); M_['float32'] = as_float(m, f32)
                for a, x in M_.items(): r[a + ', autocast'] = kept(lambda: att(q32, k32, v32, attn_mask=x)) - base
        H_[t] = r; del M_, x, m, q32, k32, v32
    out['kept beyond is_causal, each of 3 calls'] = H_
    T = 64; q, k, v = qkv(T=T); m = tri(T).clone(); m[:, :8] = False; B_ = {}      # the first 8 places are filled up: rows 0 to 7 see nothing
    for n, b in {'efficient': S.EFFICIENT_ATTENTION, 'math': S.MATH, 'cudnn': C}.items():
        with sdpa_kernel(b): y = att(q, k, v, attn_mask=m)
        B_[n] = [y.isnan().sum().item(), y[:, :, :8].abs().max().item()]
    y = (q @ k.transpose(2, 3) / 8.).masked_fill(~m, float('-inf')).softmax(-1) @ v; B_['by hand'] = [y.isnan().sum().item(), None]; out['rows that see nothing: nan, largest'] = B_
    save('extra', out)
elif part == 'flexcost':
    from torch.nn.attention.flex_attention import create_block_mask, flex_attention
    from torch.nn.attention.varlen import varlen_attn
    from torch._dynamo.utils import counters
    out = {}; T = 4096; L = [[900, 1500, 400, 1296], [2100, 700, 1296]]; num = lambda R: torch.stack([torch.repeat_interleave(torch.arange(len(r)), torch.tensor(r)) for r in R]).to(dev); text = num(L)
    def rule(b, h, q_place, k_place): return (text[b, q_place] == text[b, k_place]) & (q_place >= k_place)
    P_ = {}
    for t in (1024, 2048, 4096): clean(); a = torch.cuda.memory_allocated(); torch.cuda.reset_peak_memory_stats(); blocks = create_block_mask(rule, 2, None, t, t, device=dev); P_[t] = [torch.cuda.max_memory_allocated() - a, torch.cuda.memory_allocated() - a]
    out['making the block mask: peak, kept'] = P_
    q, k, v = qkv(T=T, grad=True); g = torch.randn_like(q); flex = torch.compile(flex_attention); m = ((text[:, :, None] == text[:, None, :]) & tri(T))[:, None]; way = lambda y: torch.autograd.grad(y, (q, k, v), g)
    way(flex(q, k, v, block_mask=blocks)); G_ = [counters['stats']['unique_graphs']]; old = blocks
    for R in ([[1100, 996, 700, 1300], [500, 1700, 1000, 896]], [[4000, 96], [1000, 3096]], L): text = num(R); blocks = create_block_mask(rule, 2, None, T, T, device=dev); way(flex(q, k, v, block_mask=blocks)); G_.append(counters['stats']['unique_graphs'])
    out['graphs after 1, 2, 3, 4 sets of texts'] = G_
    out['memory, compiled'] = memory(lambda: (flex(q, k, v, block_mask=blocks), way))
    with warnings.catch_warnings(): warnings.simplefilter('ignore'); out['memory, not compiled'] = memory(lambda: (flex_attention(q, k, v, block_mask=blocks), way))
    flat = lambda x: x.detach().transpose(1, 2).reshape(2 * T, 8, 64).requires_grad_(); n = [x for r in L for x in r]; cu = torch.tensor([0] + n, device=dev).cumsum(0).int(); Q = [flat(x) for x in (q, k, v)]; gf = torch.randn_like(Q[0]); vl = lambda: varlen_attn(*Q, cu, cu, max(n), max(n), window_size=(-1, 0))
    out['memory, varlen laid out'] = memory(lambda: (vl(), lambda y: torch.autograd.grad(y, Q, gf)))
    def quiet(f):
        def h():
            with torch.no_grad(): f()
        return h
    with warnings.catch_warnings(): warnings.simplefilter('ignore'); out['forward ms'] = rounds({'compiled': quiet(lambda: flex(q, k, v, block_mask=blocks)), 'not compiled': quiet(lambda: flex_attention(q, k, v, block_mask=blocks))}, 6)
    out['forward and back ms'] = rounds({'compiled': lambda: way(flex(q, k, v, block_mask=blocks)), 'varlen, laid out': lambda: torch.autograd.grad(vl(), Q, gf)}, 30)
    fm = tri(T).expand(2, 1, T, T).clone(); fm[:, :, :, :8] = False; text = torch.zeros(2, T, dtype=torch.long, device=dev); text[:, :8] = -1
    def blind(b, h, q_place, k_place): return (text[b, k_place] >= 0) & (q_place >= k_place)
    y = flex(q, k, v, block_mask=create_block_mask(blind, 2, None, T, T, device=dev)); out['rows that see nothing: nan, largest'] = [y.isnan().sum().item(), y[:, :, :8].abs().max().item()]
    save('flexcost', out)
elif part == 'round2':                   # which layouts, how many windows, cuDNN with a mask, one table for all, checkpointing, varlen_attn
    from torch.nn.attention.varlen import varlen_attn
    from torch.utils.checkpoint import checkpoint
    R = {}; T = 1024; m = tri(T); E_, F_, C_ = S.EFFICIENT_ATTENTION, S.FLASH_ATTENTION, S.CUDNN_ATTENTION; rnd = lambda *z: torch.randn(*z, device=dev, dtype=b16)
    c = rnd(2, 8, T, 64); L7 = [x.view(2, T, 8, 64).transpose(1, 2) for x in rnd(2, T, 3 * 512).split(512, 2)]; big = tri(4096); r = {}
    def look(n, x, f): r[n] = [x.stride(-1), x.is_contiguous(), name(f)]
    look('lesson 7: view, transpose(1, 2), is_causal', L7[0], lambda: att(*L7, is_causal=True)); look('lesson 7: view, transpose(1, 2), mask', L7[0], lambda: att(*L7, attn_mask=m))
    for n, x in {'transpose(2, 3)': rnd(2, 8, 64, T).transpose(2, 3), '[..., ::2]': rnd(2, 8, T, 128)[..., ::2], 'every second place': rnd(2, 8, 2 * T, 64)[:, :, ::2], 'permute(2, 0, 3, 1, 4)': rnd(2, T, 3, 8, 64).permute(2, 0, 3, 1, 4)[0]}.items():
        look('q ' + n, x, lambda: att(x, c, c, is_causal=True)); look('v ' + n, x, lambda: att(c, c, x, is_causal=True))
    for n, x in {'.t()': torch.ones(T, T, dtype=Bool, device=dev).triu().t(), 'cut from 4,096': big[:T, :T], 'expanded over windows and heads': m.expand(2, 8, T, T), 'expanded over rows': m[-1:].expand(T, T), 'expanded over the last dimension': torch.ones(T, 1, dtype=Bool, device=dev).expand(T, T)}.items(): look('mask ' + n, x, lambda: att(c, c, c, attn_mask=x))
    x = rnd(2, 8, 64, T).transpose(2, 3)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always'); att(x, c, c, is_causal=True); r['warnings by default'] = len(w)
        with sdpa_kernel(F_): r['only flash'] = name(lambda: att(x, c, c, is_causal=True))
        r['its warning'] = [ptw.scrub(str(z.message)) for z in w if 'stride' in str(z.message)][:1]
    R['layout'] = r; W = {}              # the shortcut and the number of windows
    for T, B, n in ((256, 2, 60), (256, 32, 30), (1024, 2, 30), (1024, 8, 10), (4096, 2, 6)):
        q, k, v = qkv(B=B, T=T, grad=True); g = torch.randn_like(q); m = tri(T)
        def arm(b, **kw):
            def f():
                with sdpa_kernel(b): y = att(q, k, v, **kw)
                return torch.autograd.grad(y, (q, k, v), g)
            return f
        A = {'flash, is_causal': arm(F_, is_causal=True), 'efficient, is_causal': arm(E_, is_causal=True), 'efficient, no mask': arm(E_), 'efficient, bool mask': arm(E_, attn_mask=m), 'cudnn, is_causal': arm(C_, is_causal=True), 'cudnn, bool mask': arm(C_, attn_mask=m)}; W[f'{T} places, {B} windows'] = rounds(A, n)
    R['windows'] = W
    def forward(b, **kw):
        def f():
            with sdpa_kernel(b): return att(q, k, v, **kw)
        return f
    R['cudnn, bool mask: kept'] = memory(lambda: (forward(C_, attn_mask=m)(), lambda y: torch.autograd.grad(y, (q, k, v), g)))['kept after forward, result included']
    a, b, z = (qkv(T=4096)[i].float() for i in range(3)); q, k, v = qkv(T=4096); R['cudnn, bool mask: gap to math'] = (forward(C_, attn_mask=m)().float() - forward(S.MATH, attn_mask=m)().float()).abs().max().item(); del a, b, z
    three = [F_, C_, E_]; r = {}
    for d in (64, 512):
        a = qkv(D=d, T=1024)
        for n, kw in (('is_causal', dict(is_causal=True)), ('mask', dict(attn_mask=tri(1024)))):
            with sdpa_kernel(three, set_priority=True): r[f'{d} a head, {n}'] = name(lambda: att(*a, **kw))
    R['flash, cudnn, efficient in this order'] = r; r = {}  # the calls of the table that ended at math: would cuDNN take them?
    c = {dt: qkv(dt=dt) for dt in (b16, f32, f64)}; h50 = qkv(D=50); tn = torch.ones(1024, 1024, dtype=Bool, device=dev).triu().t(); m1 = tri(1024); qt = c[b16][0].transpose(2, 3).contiguous().transpose(2, 3)
    for n, a, kw in (('mask, 50 a head', h50, dict(attn_mask=m1)), ('mask.t()', c[b16], dict(attn_mask=tn)), ('queries transpose(2, 3)', [qt, *c[b16][1:]], dict(is_causal=True)), ('float32, mask', c[f32], dict(attn_mask=m1)), ('float64, is_causal', c[f64], dict(is_causal=True)), ('float64, mask', c[f64], dict(attn_mask=m1)), ('bfloat16, mask', c[b16], dict(attn_mask=m1))):
        with warnings.catch_warnings(), sdpa_kernel(C_): warnings.simplefilter('ignore'); r[n] = name(lambda: att(*a, **kw))
    R['only cudnn'] = r; r = {}; full = as_float(tri(4096), b16)
    for t in (1000, 1004, 1024, 4088, 4090):  # is the 16-bit table shared or copied? the saved tensor tells
        a = qkv(T=t, grad=True)
        for n, x in (('own', full[:t, :t].clone()), ('cut', full[:t, :t])):
            with sdpa_kernel(E_): y = att(*a, attn_mask=x)
            r[f'{t} {n}'] = 'shared' if y.grad_fn._saved_attn_bias.untyped_storage().data_ptr() == x.untyped_storage().data_ptr() else 'copied'
    R['16-bit table'] = r; r = {}        # sdpa_kernel around a checkpointed function
    def go(b, re, inside, both=False):
        a = qkv(grad=True); box = {}
        def body(*z):
            if not inside: return att(*z, is_causal=True)
            with sdpa_kernel(b): return att(*z, is_causal=True)
        def fwd():
            if inside: box['y'] = checkpoint(body, *a, use_reentrant=re)
            else:
                with sdpa_kernel(b): box['y'] = checkpoint(body, *a, use_reentrant=re)
        def back():
            if both:
                with sdpa_kernel(b): box['y'].float().sum().backward()
            else: box['y'].float().sum().backward()
        out = [list(names_in(fwd))]
        try: out.append(list(names_in(back)))
        except Exception as e: out.append('error: ' + str(e).split('\n')[0])
        return out
    for n, b in (('flash', F_), ('efficient', E_)):
        for re in (False, True): r[f'{n}, use_reentrant={re}'] = go(b, re, False)
    r['efficient, with inside the function'] = go(E_, False, True); r['efficient, backward inside a with'] = go(E_, False, False, True); R['checkpoint'] = r
    T = 4096; q, k, v = rnd(3, 2, T, 512); flat = [x.reshape(2 * T, 8, 64) for x in (q, k, v)]; L = [900, 1500, 400, 1296, 2100, 700, 1296]; st = torch.tensor([0] + L, device=dev).cumsum(0).int()  # varlen_attn as in code/varlen.py
    text = torch.repeat_interleave(torch.arange(7), torch.tensor(L)).to(dev).view(2, T); p = torch.arange(T, device=dev); m = ((text[:, :, None] == text[:, None, :]) & (p[:, None] >= p))[:, None]
    ref = att(*[x.view(2, T, 8, 64).transpose(1, 2) for x in (q, k, v)], attn_mask=m); vl = lambda a=flat, s=st, **kw: varlen_attn(*a, s, s, 2100, 2100, **kw); gap = lambda y: (y.view(2, T, 8, 64).transpose(1, 2).float() - ref.float()).abs().max().item(); w = dict(window_size=(-1, 0)); r = {'starts': st.tolist(), 'gap': gap(vl(**w)), 'gap, default window_size': gap(vl())}
    def attempt(f):
        try: return 'ran, gap %g' % gap(f())
        except Exception as e: return 'error: ' + ptw.scrub(str(e)).split('\n')[0]
    r['float32'] = attempt(lambda: vl([x.float() for x in flat], **w)); r['starts int64'] = attempt(lambda: vl(s=st.long(), **w))
    with torch.autocast('cuda', dtype=b16):
        r['float32 under autocast'] = attempt(lambda: vl([x.float() for x in flat], **w)); net = torch.nn.Linear(512, 1536, device=dev); r['Linear under autocast'] = str(vl([x.reshape(2 * T, 8, 64) for x in net(q.float()).split(512, 2)], **w).dtype)
    a = [x.detach().clone().requires_grad_() for x in flat]; r['kept'] = memory(lambda: (vl(a, **w), lambda y: y.float().sum().backward()))['kept after forward, result included']; R['varlen'] = r
    save('round2', R)
elif part == 'blocks':                   # the block mask, made as it is or by a compiled function
    from torch.nn.attention.flex_attention import create_block_mask, flex_attention
    from torch._dynamo.utils import counters
    graphs = lambda: counters['stats']['unique_graphs']; make = torch.compile(create_block_mask); R = {}
    def number(starts, f=1):
        t = torch.zeros(2, 4096 * f, dtype=torch.long, device=dev)
        for i, ps in enumerate(starts):
            for p_ in ps: t[i, p_ * f:] += 1
        return t
    def rule(b, h, q_place, k_place): return (text[b, q_place] == text[b, k_place]) & (q_place >= k_place)
    def peak(f): clean(); a = torch.cuda.memory_allocated(); torch.cuda.reset_peak_memory_stats(); torch.cuda.synchronize(); s = time.perf_counter(); y = f(); torch.cuda.synchronize(); return [torch.cuda.max_memory_allocated() - a, 1e3 * (time.perf_counter() - s)], y
    for f in (1, 4):
        T = 4096 * f; r = {}
        for n, starts in (('first texts', [[900, 2400, 2800], [2100, 2800]]), ('next texts', [[1100, 2096, 2796], [500, 2200]])):
            text = number(starts, f); g0 = graphs(); c1, _ = peak(lambda: make(rule, 2, None, T, T)); c2, A = peak(lambda: make(rule, 2, None, T, T)); pl, B = peak(lambda: create_block_mask(rule, 2, None, T, T))
            r[n] = {'compiled, call 1: bytes, ms': c1, 'compiled, call 2': c2, 'as it is': pl, 'same tiles': all(torch.equal(getattr(A, z), getattr(B, z)) for z in ('kv_num_blocks', 'full_kv_num_blocks')), 'new graphs': graphs() - g0}
        r['ms'] = rounds({'compiled': lambda: make(rule, 2, None, T, T), 'as it is': lambda: create_block_mask(rule, 2, None, T, T)}, 5); R[str(T)] = r
    T = 4096; q, k, v = qkv(T=T); attend = torch.compile(flex_attention); r = {}; g0 = graphs()
    for n, t in (('first', number([[900, 2400, 2800], [2100, 2800]])), ('new values', number([[1100, 2096, 2796], [500, 2200]])), ('int32', number([[1100], [500]]).int())): text = t; attend(q, k, v, block_mask=create_block_mask(rule, 2, None, T, T)); r[n] = graphs() - g0
    R['graphs of the kernel so far'] = r; save('blocks', R)
