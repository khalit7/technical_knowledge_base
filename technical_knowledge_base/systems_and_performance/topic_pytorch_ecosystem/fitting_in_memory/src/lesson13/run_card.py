"""Everything of lesson 13 that needs the card. One part per call, each under 100 s; results go into card.json, the memory of single steps into traces.json.
usage (from gpu_run.sh, which holds the lock): python run_card.py <part>      parts: programs | extra | trace | more | limits | snippets | snapshot <folder outside the repository> | adv | grid | round1 | vocab | ways <0 to 4> | round2 | steps"""
import json, os, re, subprocess, sys, statistics
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.normpath(H + '/../../../src'); C = H + '/code'
sys.path[:0] = [C, W + '/model', W + '/world']
os.environ['PYTHONPATH'] = ':'.join([C, W + '/model']); os.environ['OMP_NUM_THREADS'] = '4'
part = sys.argv[1]

def save(name, value, file='card.json'):
    f = f'{H}/{file}'; d = json.load(open(f)) if os.path.exists(f) else {}; d[name] = value; json.dump(d, open(f, 'w'), indent=1 if file == 'card.json' else None)

def scrub(s): return re.sub(r'(?<![\w/:.])(?:/[\w.+@~-]+)+/(?=[\w.+-])', '', s)

if part == 'programs':
    names = sys.argv[2:] or ['puzzle', 'moments', 'grow', 'again', 'pieces', 'limit']
    for n in names:
        runs = [subprocess.run([sys.executable, '-B', f'{n}.py'], cwd=C, capture_output=True, text=True) for _ in range(1 if n in ('limit', 'moments') else 3)]
        save(n, [{'out': r.stdout.rstrip(), 'err': scrub(r.stderr.rstrip())} for r in runs]); print(n, runs[-1].stdout, scrub(runs[-1].stderr)[-1500:])
    sys.exit()

import torch
from model import CHARS, GPTConfig, get_batch, make_model
from fit import build, peak_mb, step
from timing import time_ms
from pieces import step_in_pieces
torch.set_num_threads(4); mem = torch.cuda.memory
now = lambda: torch.cuda.memory_allocated() / 1e6

if part == 'extra':
    out = {}
    # inference: the model alone, forward without a record; and evaluation with the record on
    cfg = GPTConfig(batch_size=64); m = make_model(cfg, 'cuda').eval(); x, y = get_batch(cfg, 0, 'cuda'); b = now()
    def quiet():
        with torch.no_grad(): m(x, y)
    out['no_grad, batch 64'] = {'model': b, 'peak': peak_mb(quiet)}
    out['forward with a record, batch 64'] = {'peak': peak_mb(lambda: m(x, y))}
    del m, x, y
    # wide model, 512: checkpointing and pieces, three rounds each in turn
    for name, ch in (('small, batch 64', dict(batch_size=64)), ('width 512, batch 64', dict(batch_size=64, d_model=512, n_head=8)), ('width 1024, batch 64', dict(batch_size=64, d_model=1024, n_head=16))):
        r = {'plain': [], 'checkpoint': [], 'pieces 8': []}; pk = {}
        for _ in range(3):
            for how in r:
                M = build(checkpoint=how == 'checkpoint', **ch); f = (lambda: step_in_pieces(*M, 8)) if how == 'pieces 8' else (lambda: step(*M)); f(); pk[how] = peak_mb(f); r[how].append(time_ms(f)); del M
        out[name] = {'peak': pk, 'ms': r}
    # pieces: are the slopes those of the whole batch?
    model, opt, x, y = build(batch_size=64); g = []
    for p in (1, 8):
        for a, b in zip(x.chunk(p), y.chunk(p)): (model(a, b)[1] / p).backward()
        g.append([q.grad.clone() for q in model.parameters()]); opt.zero_grad()
    out['slopes, whole against 8 pieces'] = {'largest difference': max((u - v).abs().max().item() for u, v in zip(*g)), 'largest slope': max(u.abs().max().item() for u in g[0])}
    del model, opt, x, y, g
    # pieces with checkpointing; one window
    M = build(batch_size=64, checkpoint=True); f = lambda: step_in_pieces(*M, 8); f(); out['8 pieces and checkpoint, batch 64'] = peak_mb(f); del M
    # the update by itself
    for how, kw in (('foreach, the default', {}), ('fused', dict(fused=True)), ('one after the other', dict(foreach=False))):
        model, _, x, y = build(); o = torch.optim.AdamW(model.parameters(), lr=6e-4, **kw); step(model, o, x, y); model(x, y)[1].backward(); b = now(); out['update, ' + how] = {'before': b, 'peak': peak_mb(o.step)}; del model, o, x, y
    # SGD keeps nothing
    model, _, x, y = build(); o = torch.optim.SGD(model.parameters(), lr=.1); step(model, o, x, y); out['SGD'] = {'between steps': now(), 'peak': peak_mb(lambda: step(model, o, x, y))}; del model, o, x, y
    save('extra', out); print(json.dumps(out, indent=1))

if part == 'trace':
    # Every piece of memory that one step takes and gives back, by kind. PyTorch 2.16 can write a note on a piece (_annotate_tensor): 'kept' when autograd keeps it, 'slopes' for .grad.
    def trace(name, **ch):
        torch.cuda.empty_cache(); M = model, opt, x, y = build(**ch); step(*M); base = torch.cuda.memory_allocated(); mark = lambda s: mem._annotate_tensor(x, 'phase ' + s)
        torch.cuda.reset_peak_memory_stats(); mem._record_memory_history(max_entries=100000, context='all', stacks='all', clear_history=True)
        def pack(t): mem._annotate_tensor(t, 'kept'); return t
        mark('forward')
        with torch.autograd.graph.saved_tensors_hooks(pack, lambda t: t): s, l = model(x, y)
        mark('backward'); l.backward(); del s, l
        for p in model.parameters(): mem._annotate_tensor(p.grad, 'slopes')
        mark('update'); opt.step(); mark('clear'); opt.zero_grad(); mark('end')
        ev = [e for t in mem._snapshot()['device_traces'] for e in t]; mem._record_memory_history(enabled=None); top = torch.cuda.max_memory_allocated()
        live, seq, phase = {}, [], ''
        for e in ev:
            a = e['action']
            if a == 'alloc':
                fr = e['frames']; py = [f for f in fr if f['filename'].endswith(('model.py', 'linear.py', 'functional.py', 'normalization.py'))]
                kind = 'matmul workspace' if any('allocateCUDABlasWorkspace' in f['name'] for f in fr) else 'made again' if phase == 'backward' and any(f['filename'].endswith('checkpoint.py') for f in fr) else 'other'
                live[e['addr']] = k = {'kind': kind, 'size': e['size'], 'line': f"{py[0]['filename'].split('/')[-1]}:{py[0]['line']}" if py else ''}; seq.append((+1, k, phase))
            elif a == 'free_completed' and e['addr'] in live: seq.append((-1, live.pop(e['addr']), phase))
            elif a == 'annotate':
                q = e['user_metadata']
                if q.startswith('phase'): phase = q[6:]; seq.append((0, None, phase))
                elif e['addr'] in live and live[e['addr']]['kind'] != 'slopes': live[e['addr']]['kind'] = q
        K = ['slopes', 'kept', 'made again', 'matmul workspace', 'other']; cur = dict.fromkeys(K, 0); rows = [[0] * 5 + ['forward']]
        for d, k, ph in seq:
            if d: cur[k['kind']] += d * k['size']
            rows.append([cur[q] for q in K] + [ph])
        t = [sum(r[:5]) for r in rows]; i = t.index(max(t)); print(name, 'base', base, 'peak', top, 'replayed', base + max(t), 'at', i, 'of', len(rows), rows[i])
        for ph in ('forward', 'backward', 'update', 'clear'): r = [q for q in rows if q[5] == ph]; print('   ', ph, 'ends', r[-1][:5], 'highest', max(sum(q[:5]) for q in r) + base)
        save(name, {'changes': ch, 'parameters': sum(p.numel() for p in model.parameters()) * 4, 'base': base, 'peak': top, 'kinds': K, 'rows': rows}, 'traces.json')
    trace('batch 8'); trace('batch 64', batch_size=64); trace('batch 64, checkpoint', batch_size=64, checkpoint=True); trace('batch 1', batch_size=1)
    trace('wide, batch 1', batch_size=1, d_model=1024, n_head=16)

if part == 'snapshot':
    import pickle
    folder = sys.argv[2]; os.makedirs(folder, exist_ok=True)
    for name, ch in (('step8', {}), ('step64', dict(batch_size=64)), ('step64again', dict(batch_size=64, checkpoint=True))):
        torch.cuda.empty_cache(); mem._record_memory_history(max_entries=100000, stacks='python', clear_history=True); M = build(**ch); step(*M)
        mem._record_memory_history(max_entries=100000, stacks='python', clear_history=True); step(*M); s = mem._snapshot(); mem._record_memory_history(enabled=None); del M
        def clean(o):
            if isinstance(o, dict): return {k: (v.split('/')[-1] if k == 'filename' else clean(v)) for k, v in o.items()}
            return [clean(v) for v in o] if isinstance(o, (list, tuple)) else o
        pickle.dump(clean(s), open(f'{folder}/{name}.pickle', 'wb')); print(name, os.path.getsize(f'{folder}/{name}.pickle'))
    r = subprocess.run([sys.executable, '-B', C + '/record.py'], cwd=folder, capture_output=True, text=True); print(r.stdout, r.stderr[-500:], os.path.getsize(folder + '/step.pickle')); save('record', {'bytes': os.path.getsize(folder + '/step.pickle')})

if part == 'adv':
    from functools import partial
    from collections import Counter
    from torch.utils.checkpoint import checkpoint, create_selective_checkpoint_contexts, CheckpointPolicy
    import torch.nn.functional as F
    from torch.nn.modules.linear_cross_entropy_options import LinearCrossEntropyOptions
    out = {}; aten = torch.ops.aten; ch = dict(batch_size=64, d_model=512, n_head=8)
    from ptw import count_ops
    M = build(**ch); step(*M); _, ops = count_ops(lambda: M[0](M[2], M[3])); out['attention operator, float32'] = [k for k in ops if 'attention' in k]; print(ops); del M, _
    SETS = {'every block again': None, 'save the matmuls': {aten.mm.default, aten.addmm.default, aten.bmm.default, aten._scaled_dot_product_efficient_attention.default}, 'save attention only': {aten._scaled_dot_product_efficient_attention.default}, 'wrong name (the CPU kernel)': {aten._scaled_dot_product_flash_attention_for_cpu.default}}
    def forward(model, x, y, saved):
        h = model.tok(x) + model.pos(torch.arange(x.shape[1], device=x.device)); pol = lambda ctx, op, *a, **k: CheckpointPolicy.MUST_SAVE if op in saved else CheckpointPolicy.PREFER_RECOMPUTE
        for b in model.blocks: h = checkpoint(b, h, use_reentrant=False, **({'context_fn': partial(create_selective_checkpoint_contexts, pol)} if saved else {}))
        s = model.head(model.ln_f(h)); return F.cross_entropy(s.view(-1, s.size(-1)), y.view(-1))
    for name, saved in {'nothing again': 0, **SETS}.items():
        model, opt, x, y = build(**ch)
        def f():
            l = model(x, y)[1] if saved == 0 else forward(model, x, y, saved); l.backward(); opt.step(); opt.zero_grad(); return l
        f(); out['sac: ' + name] = {'peak': peak_mb(f), 'ms': time_ms(f), 'loss': f().item()}; print(name, out['sac: ' + name]); del model, opt, x, y, f
    # kept tensors in main memory
    for pin in (False, True):
        model, opt, x, y = build(**ch)
        def f():
            with torch.autograd.graph.save_on_cpu(pin_memory=pin): l = model(x, y)[1]
            l.backward(); opt.step(); opt.zero_grad()
        f(); out[f'save_on_cpu, pin_memory={pin}'] = {'peak': peak_mb(f), 'ms': time_ms(f, repeats=10)}; print(pin, out[f'save_on_cpu, pin_memory={pin}']); del model, opt, x, y, f
    # save_on_cpu around selective checkpointing: the keyword of 2.16
    for v in (None, True, False):
        model, opt, x, y = build(); pol = lambda ctx, op, *a, **k: CheckpointPolicy.MUST_SAVE if op in SETS['save the matmuls'] else CheckpointPolicy.PREFER_RECOMPUTE
        try:
            with torch.autograd.graph.save_on_cpu(): h = checkpoint(model.blocks[0], model.tok(x), use_reentrant=False, context_fn=partial(create_selective_checkpoint_contexts, pol), respect_saved_tensors_hooks=v)
            h.sum().backward(); out[f'respect_saved_tensors_hooks={v}'] = 'runs'
        except RuntimeError as e: out[f'respect_saved_tensors_hooks={v}'] = str(e)
        print(v, out[f'respect_saved_tensors_hooks={v}']); del model, opt, x, y
    # a real vocabulary
    for name, o in (('head, then cross_entropy', 0), ('linear_cross_entropy, as it comes', None), ('linear_cross_entropy, in chunks', LinearCrossEntropyOptions())):
        model, opt, x, y = build(vocab_size=50257)
        def f():
            if o == 0: l = model(x, y)[1]
            else:
                h = model.tok(x) + model.pos(torch.arange(64, device='cuda'))
                for b in model.blocks: h = b(h)
                h = model.ln_f(h); l = F.linear_cross_entropy(h.view(-1, 256), model.head.weight, y.view(-1), options=o)
            l.backward(); opt.step(); opt.zero_grad(); return l
        f(); s = now(); pk = peak_mb(f); out['V 50,257: ' + name] = {'between': s, 'peak': pk, 'ms': time_ms(f), 'loss': f().item()}; print(name, out['V 50,257: ' + name]); del model, opt, x, y, f
    # the workspace of a matmul
    B = torch.backends.cuda; out['workspace, bytes'] = B.cublas_workspace_size()
    for size in (32 * 2 ** 20, 8 * 2 ** 20, 0):
        B.cublas_workspace_size(size); M = build(); step(*M); out[f'workspace {size}'] = {'peak': peak_mb(lambda: step(*M)), 'ms': time_ms(lambda: step(*M))}; print(size, out[f'workspace {size}']); del M
    B.cublas_workspace_size(32 * 2 ** 20)
    save('adv', out)

if part == 'grid':
    G = []; base = dict(batch_size=8, block_size=64, n_layer=4, d_model=256, n_head=4, vocab_size=43)
    for ch in ({}, dict(batch_size=1), dict(batch_size=64), dict(block_size=256), dict(n_layer=12), dict(d_model=768, n_head=12), dict(d_model=1024, n_head=16, batch_size=2), dict(vocab_size=50257), dict(vocab_size=50257, batch_size=64), dict(d_model=768, n_head=12, n_layer=12, block_size=1024, vocab_size=50257, batch_size=4), dict(d_model=512, n_head=8, n_layer=8, block_size=256, batch_size=16)):
        for again in (False, True):
            torch.cuda.empty_cache(); c = {**base, **ch}; cfg = GPTConfig(**c, checkpoint=again); model = make_model(cfg, 'cuda'); opt = torch.optim.AdamW(model.parameters(), lr=6e-4); x = torch.randint(43, (cfg.batch_size, cfg.block_size), device='cuda'); step(model, opt, x, x); s = now()
            q = model(x, x); kept = now() - s; del q; G.append({**c, 'again': again, 'parameters': sum(p.numel() for p in model.parameters()), 'stays': s, 'kept': kept, 'peak': peak_mb(lambda: step(model, opt, x, x))}); print(G[-1]); del model, opt, x
    save('grid', G)

if part == 'more':
    out = {}
    for b in (1, 2, 4, 8, 16, 32, 64):
        torch.cuda.empty_cache(); M = build(batch_size=b); step(*M); s = now(); q = M[0](M[2], M[3]); k = now() - s; del q; out[f'batch {b}'] = {'stays': s, 'kept': k, 'peak': peak_mb(lambda: step(*M))}; del M
    B = torch.backends.cuda; save('more', out); out['workspace, bytes'] = B.cublas_workspace_size()
    for size in (32 * 2 ** 20, 8 * 2 ** 20, 0):
        torch.cuda.empty_cache(); B.cublas_workspace_size(size); M = build(); step(*M); out[f'workspace {size}'] = {'peak': peak_mb(lambda: step(*M)), 'ms': [time_ms(lambda: step(*M)) for _ in range(3)]}; del M
    B.cublas_workspace_size(32 * 2 ** 20); save('more', out)
    for name, ch, p in (('8 pieces and checkpoint', dict(checkpoint=True), 8), ('checkpoint', dict(checkpoint=True), 1), ('plain', {}, 1), ('8 pieces', {}, 8)):
        torch.cuda.empty_cache(); M = build(batch_size=64, **ch); f = lambda: step_in_pieces(*M, p); f(); out[name] = {'peak': peak_mb(f), 'ms': time_ms(f)}; del M
    for how, kw in (('foreach, the default', {}), ('fused', dict(fused=True))):     # few windows, a wide model: the update can be the highest moment
        torch.cuda.empty_cache(); model, _, x, y = build(d_model=1024, n_head=16, batch_size=1); o = torch.optim.AdamW(model.parameters(), lr=6e-4, **kw); step(model, o, x, y); out['width 1024, 1 window, ' + how] = {'stays': now(), 'peak': peak_mb(lambda: step(model, o, x, y))}; del model, o, x, y, _
    save('more', out); print('left over, MB', now())      # must be about 0: a stray tensor would lift the trace
    # the bytes in use after every allocation and release, for a step in 8 pieces
    torch.cuda.empty_cache(); M = build(batch_size=64); step_in_pieces(*M, 8); base = torch.cuda.memory_allocated(); mem._record_memory_history(max_entries=100000, stacks='python', clear_history=True); step_in_pieces(*M, 8)
    ev = [e for t in mem._snapshot()['device_traces'] for e in t]; mem._record_memory_history(enabled=None); t = base; T = [base]
    for e in ev:
        t += e['size'] * {'alloc': 1, 'free_completed': -1}.get(e['action'], 0)
        if e['action'] in ('alloc', 'free_completed'): T.append(t)
    save('8 pieces, bytes in use', T, 'traces.json'); print('pieces, events', len(T), 'highest', max(T))
    save('more', out); print(json.dumps(out, indent=1))

if part == 'limits':          # one fresh process for each row
    code = """import sys, torch
from fit import build, step
from pieces import step_in_pieces
how, limit = sys.argv[1], float(sys.argv[2])
torch.cuda.set_per_process_memory_fraction(limit * 1e6 / torch.cuda.get_device_properties(0).total_memory)
M = build(batch_size=64, checkpoint=how in ('checkpoint', 'both')); f = (lambda: step_in_pieces(*M, 8)) if how in ('pieces', 'both') else (lambda: step(*M))
try:
    for _ in range(3): f()
    print('fits; allocated', torch.cuda.max_memory_allocated() / 1e6, 'reserved', torch.cuda.max_memory_reserved() / 1e6)
except torch.OutOfMemoryError as e: print('out of memory:', str(e).split('.  See')[0])"""
    out = {}
    for how, L in (('plain', (450, 425, 400, 375, 350)), ('checkpoint', (250, 225, 200, 175)), ('pieces', (200, 175, 150, 125)), ('both', (175, 150, 125, 100))):
        for l in L:
            r = subprocess.run([sys.executable, '-B', '-c', code, how, str(l)], cwd=C, capture_output=True, text=True); out[f'{how}, {l} MB'] = r.stdout.strip() or r.stderr[-300:]; print(how, l, out[f'{how}, {l} MB'][:230]); save('limits', out)

if part == 'snippets':        # the code blocks of Advanced, exactly as printed
    import html
    B = [html.unescape(re.sub(r'<[^>]+>', '', b)) for b in re.findall(r'<pre class="fm-code">(.*?)</pre>', open(H + '/../parts/30_tab_adv.html').read(), re.S)]; out = {}
    a = {}; exec(B[0], a); model, opt, x, y = build(); h = model.tok(x) + model.pos(torch.arange(x.shape[1], device=x.device))
    for b in model.blocks: h = a['forward_block'](b, h)
    model._loss = None; F = torch.nn.functional; l = F.cross_entropy(model.head(model.ln_f(h)).flatten(0, 1), y.flatten()); l.backward(); out['A1'] = [l.item(), model(x, y)[1].item()]
    a = {}; exec(B[1], a); a['loss'].backward(); out['A2'] = a['loss'].item(); a = {}; exec(B[2], a); out['A3'] = a['loss'].item(); 
    del model, opt, x, y, h, b, l, a; torch.cuda.empty_cache(); cfg = GPTConfig(vocab_size=50257); model = make_model(cfg, 'cuda'); opt = torch.optim.AdamW(model.parameters(), lr=6e-4); x, y = get_batch(cfg, 0, 'cuda')      # who holds the scores during backward?
    def held(): scores, loss = model(x, y); loss.backward(); opt.step(); opt.zero_grad()
    def gone(): scores, loss = model(x, y); del scores; loss.backward(); opt.step(); opt.zero_grad()
    held(); out['V 50,257: scores held, let go'] = [peak_mb(held), peak_mb(gone)]; save('snippets', out); print(len(B), out)

if part == 'round1':          # after the first review
    import pickle, tempfile
    from collections import Counter
    from ptw import count_ops
    from turns import in_turns
    from torch.utils.checkpoint import set_checkpoint_early_stop
    out = {}; big = {'small': {}, 'width 512': dict(d_model=512, n_head=8), 'width 1024': dict(d_model=1024, n_head=16)}
    def prep(ch):
        def prepare(way):
            M = build(batch_size=64, checkpoint=way != 'plain', **ch)
            def run():
                with set_checkpoint_early_stop(way != 'again, all of forward'): step(*M)
            return run
        return prepare
    for n, ch in big.items(): out['in turns, ' + n] = in_turns(prep(ch), ('plain', 'again', 'again, all of forward')); torch.cuda.empty_cache(); save('round1', out)
    def both(way):
        M = build(batch_size=64, checkpoint='again' in way); return lambda: step_in_pieces(*M, 8 if '8' in way else 1)
    out['ways, in turns'] = in_turns(both, ('plain', 'again', '8 pieces', '8 pieces, again')); torch.cuda.empty_cache()
    def wide(p): M = build(batch_size=64, d_model=1024, n_head=16); return lambda: step_in_pieces(*M, p)
    out['width 1024, pieces in turns'] = {str(k): v for k, v in in_turns(wide, (1, 8)).items()}; torch.cuda.empty_cache(); save('round1', out)
    for again in (False, True): M = build(checkpoint=again); l = M[0](M[2], M[3])[1]; ops = count_ops(l.backward)[1]; out[f'matmuls in backward, checkpoint={again}'] = {k: v for k, v in ops.items() if 'mm' in k}; M[1].zero_grad(); del l, M
    for size in (32 * 2 ** 20, 0):          # is the workspace in the peak without a record?
        torch.backends.cuda.cublas_workspace_size(size); torch.cuda.empty_cache(); m = make_model(GPTConfig(batch_size=64), 'cuda'); x, y = get_batch(GPTConfig(batch_size=64), 0, 'cuda')
        def quiet():
            with torch.no_grad(): m(x, y)
        quiet(); out[f'no_grad, 64 windows, workspace {size}'] = peak_mb(quiet); del m, x, y
    torch.backends.cuda.cublas_workspace_size(32 * 2 ** 20)
    def recorded(way):
        M = build(); mem._record_memory_history(enabled=None) if way == 'off' else mem._record_memory_history(stacks=way, max_entries=100000); return lambda: step(*M)
    out['recording, 8 windows'] = in_turns(recorded, ('off', 'python', 'all')); mem._record_memory_history(enabled=None); save('round1', out)
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run([sys.executable, '-B', C + '/oom.py'], cwd=t, capture_output=True, text=True); ev = [e for q in pickle.load(open(t + '/oom.pickle', 'rb'))['device_traces'] for e in q]; out['oom.py'] = {'last line': r.stderr.strip().split('\n')[-1][:90], 'oom events, bytes': [e['size'] for e in ev if e['action'] == 'oom']}
    save('round1', out); print(json.dumps(out, indent=1))

if part == 'vocab':           # one fresh process for each row of Advanced, A2
    code = """import sys, json, torch, torch.nn.functional as F
from fit import peak_mb
from timing import time_ms
from model import GPTConfig, get_batch, make_model
from torch.nn.modules.linear_cross_entropy_options import LinearCrossEntropyOptions
how = sys.argv[1]; cfg = GPTConfig(vocab_size=50257); m = make_model(cfg, 'cuda'); opt = torch.optim.AdamW(m.parameters(), lr=6e-4); x, y = get_batch(cfg, 0, 'cuda')
def loss_of():
    h = m.tok(x) + m.pos(torch.arange(x.shape[1], device=x.device))
    for b in m.blocks: h = b(h)
    h = m.ln_f(h).flatten(0, 1)
    if how == 'head': return F.cross_entropy(m.head(h), y.flatten())
    return F.linear_cross_entropy(h, m.head.weight, y.flatten(), **({'options': LinearCrossEntropyOptions()} if how == 'chunks' else {}))
def run():
    l = loss_of(); l.backward(); opt.step(); opt.zero_grad()
first = loss_of().item(); run(); print(json.dumps({'loss': first, 'peak': peak_mb(run), 'ms': time_ms(run)}))"""
    out = {}
    for _ in range(3):
        for how in ('head', 'as it comes', 'chunks'): r = subprocess.run([sys.executable, '-B', '-c', code, how], cwd=C, capture_output=True, text=True); out.setdefault(how, []).append(json.loads(r.stdout) if r.stdout else r.stderr[-400:])
    save('vocab', out); print(json.dumps(out, indent=1))

if part == 'ways':            # second review: when do pieces beat checkpointing? one model for each call
    from turns import in_turns
    name, bs, ch, rounds, rep = [('small, 64 windows', 64, {}, 5, 25), ('width 1024, 64 windows', 64, dict(d_model=1024, n_head=16), 5, 15), ('width 1024, 256 windows', 256, dict(d_model=1024, n_head=16), 3, 8), ('width 2048, 64 windows', 64, dict(d_model=2048, n_head=32), 3, 8), ('width 2048, 256 windows', 256, dict(d_model=2048, n_head=32), 3, 4)][int(sys.argv[2])]
    M = build(batch_size=bs, **ch); step(*M); fs = {}
    def again():
        M[0].cfg.checkpoint = True; step(*M); M[0].cfg.checkpoint = False
    fs = {'plain': lambda: step(*M), 'again': again, '2 pieces': lambda: step_in_pieces(*M, 2), '4 pieces': lambda: step_in_pieces(*M, 4)}; pk = {}; ms = {k: [] for k in fs}
    for k, f in fs.items(): torch.cuda.empty_cache(); f(); pk[k] = peak_mb(f)
    for _ in range(rounds):
        for k, f in fs.items(): f(); ms[k].append(time_ms(f, repeats=rep)[0])
    r = {k: {'peak': pk[k], 'ms': [statistics.median(v), min(v), max(v)], 'more, %': 100 * (statistics.median(v) / statistics.median(ms['plain']) - 1)} for k, v in ms.items()}
    save('ways, ' + name, r); print(name, json.dumps(r, indent=1))

if part == 'round2':
    import torch.nn.functional as F
    from ptw import count_ops
    from torch.utils.checkpoint import checkpoint
    out = {}; G = {'none': [((0, 1, 2, 3), False)], 'all four': [((i,), True) for i in range(4)], 'last left out': [((i,), i < 3) for i in range(4)], 'first left out': [((i,), i > 0) for i in range(4)], 'two as one': [((0, 1), True), ((2, 3), True)]}
    for name, ch in (('small', {}), ('width 1024', dict(d_model=1024, n_head=16))):
        m, o, x, y = build(batch_size=64, **ch)
        def loss_of(groups):
            h = m.tok(x) + m.pos(torch.arange(x.shape[1], device=x.device))
            for g, c in groups:
                def run(h, g=g):
                    for i in g: h = m.blocks[i](h)
                    return h
                h = checkpoint(run, h, use_reentrant=False) if c else run(h)
            s = m.head(m.ln_f(h)); return s, F.cross_entropy(s.view(-1, s.size(-1)), y.view(-1))
        def one(groups): s, l = loss_of(groups); l.backward(); o.step(); o.zero_grad()
        one(G['none']); r = {}; ms = {k: [] for k in G}
        for k, g in G.items(): torch.cuda.empty_cache(); one(g); r[k] = {'peak': peak_mb(lambda: one(g))}; l = loss_of(g)[1]; r[k]['multiplied again'] = sum(v for a, v in count_ops(l.backward)[1].items() if 'addmm' in a); o.zero_grad(); del l
        for _ in range(5):
            for k, g in G.items(): one(g); ms[k].append(time_ms(lambda: one(g), repeats=15)[0])
        for k, v in ms.items(): r[k]['ms'] = [statistics.median(v), min(v), max(v)]; r[k]['more, %'] = 100 * (statistics.median(v) / statistics.median(ms['none']) - 1)
        out['which blocks, ' + name] = r; del m, o, x, y
    ws = torch.backends.cuda.cublas_workspace_size
    for name, ch in (('small, 8 windows', {}), ('small, 64 windows', dict(batch_size=64)), ('width 1024, 64 windows', dict(batch_size=64, d_model=1024, n_head=16))):
        torch.cuda.empty_cache(); M = build(**ch); step(*M); S = {'32 MiB': 32 << 20, '8 MiB': 8 << 20, '0': 0}; ms = {k: [] for k in S}; r = {}
        for _ in range(5):
            for k, v in S.items(): ws(v); step(*M); ms[k].append(time_ms(lambda: step(*M), repeats=15)[0])
        for k, v in S.items(): ws(v); torch.cuda.empty_cache(); step(*M); r[k] = {'peak': peak_mb(lambda: step(*M)), 'ms': [statistics.median(ms[k]), min(ms[k]), max(ms[k])]}
        ws(32 << 20); out['workspace, ' + name] = r; del M
    save('round2', out); print(json.dumps(out, indent=1))

if part == 'steps':           # the first step against the later ones, and what the allocator rounds up
    from collections import Counter
    out = {}
    for q in (256, 512):
        torch.cuda.empty_cache(); M = build(d_model=q, n_head=q // 64); step(*M); a = torch.cuda.memory_stats(); r = M[0](M[2], M[3]); b = torch.cuda.memory_stats()
        out[f'kept at width {q}'] = {k: b[k + '_bytes.all.current'] - a[k + '_bytes.all.current'] for k in ('allocated', 'requested')}; del M, r
    for bias in (True, False):
        torch.cuda.empty_cache(); M = build(bias=bias); step(*M); mem._record_memory_history(max_entries=100000, context='all', stacks='all', clear_history=True); l = M[0](M[2], M[3])[1]
        def count(): return Counter(str(e['size']) for t in mem._snapshot()['device_traces'] for e in t if e['action'] == 'alloc' and any('allocateCUDABlasWorkspace' in f['name'] for f in e['frames']))
        a = count(); l.backward(); b = count(); mem._record_memory_history(enabled=None); out[f'places to work, bias={bias}'] = {'forward': dict(a), 'backward': dict(b - a)}; del M, l
    for name, ch in (('8 windows', {}), ('64 windows', dict(batch_size=64)), ('width 1024, 1 window', dict(batch_size=1, d_model=1024, n_head=16))):
        torch.cuda.empty_cache(); m, o, x, y = build(**ch); R = []
        for i in (1, 2, 3):
            torch.cuda.reset_peak_memory_stats(); s, l = m(x, y); l.backward(); u = torch.cuda.max_memory_allocated() / 1e6; del s, l; R.append({'step': i, 'forward and backward': u, 'update': peak_mb(o.step)}); o.zero_grad()
        out['steps, ' + name] = R; del m, o, x, y
    code = """import sys, torch
from fit import build
torch.cuda.set_per_process_memory_fraction(float(sys.argv[2]) * 1e6 / torch.cuda.get_device_properties(0).total_memory)
m, o, x, y = build(batch_size=int(sys.argv[1]))
try:
    for i in range(1, 9):
        w = 'forward'; s, l = m(x, y); w = 'backward'; l.backward(); del s, l; w = 'the update'; o.step(); o.zero_grad()
    print('8 steps')
except torch.OutOfMemoryError: print(f'out of memory in step {i}, {w}')"""
    for b, L in ((64, (350, 360, 370, 380, 390, 400, 410)), (8, (100, 110, 120, 130, 140, 150))):
        for l in L: r = subprocess.run([sys.executable, '-B', '-c', code, str(b), str(l)], cwd=C, capture_output=True, text=True); out[f'{b} windows, limit {l} MB'] = r.stdout.strip() or r.stderr[-300:]
    save('steps', out); print(json.dumps(out, indent=1))
