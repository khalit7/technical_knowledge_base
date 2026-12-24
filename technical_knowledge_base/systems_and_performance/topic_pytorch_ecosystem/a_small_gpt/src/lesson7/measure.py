"""Everything that lesson 7 prints or counts, run on torch 2.16.0, CPU, 4 threads. Writes out/<name>.json, then `join` puts them together.
usage: COURSE=<the topic's folder> OMP_NUM_THREADS=4 <venv>/bin/python -B measure.py programs|proofs|book|seeds|repair|extra|longer|round1|round2|join
Every program in code/ is run as it stands on the page. KB_TMP: a folder for temporary files."""
import contextlib, io, json, math, os, shutil, sys, tempfile, time, traceback, warnings, logging
os.environ['CUDA_VISIBLE_DEVICES'] = ''; os.environ['HF_HUB_OFFLINE'] = '1'
H = os.path.dirname(os.path.abspath(__file__)); COURSE = os.path.normpath(H + '/../../../src'); TMP = os.environ['KB_TMP']
import torch, torch.nn.functional as F
torch.set_num_threads(4); assert torch.__version__.startswith('2.16.0')
work = tempfile.mkdtemp(dir=TMP); shutil.copy(COURSE + '/model/data.txt', work + '/alice.txt'); shutil.copy(COURSE + '/world/book.txt', work + '/book.txt'); os.chdir(work)
sys.path[:0] = [H + '/code', COURSE + '/model', COURSE + '/world', COURSE + '/world/stages']
D, what = {}, sys.argv[1]
SRC = open(H + '/code/gpt.py').read(); f4 = lambda v: round(v, 4)
SPLIT = 'view(B, T, self.H, C // self.H).transpose(1, 2)'
WRONG = {'right': [], 'mask': [(', is_causal=True', '')], 'heads': [(SPLIT, 'reshape(B, self.H, T, C // self.H)'), ('y.transpose(1, 2).reshape', 'y.reshape')],
         'heads, split only': [(SPLIT, 'reshape(B, self.H, T, C // self.H)')], 'heads, by view': [(SPLIT, 'view(B, self.H, T, C // self.H)')],
         'places': [(' + self.pos(torch.arange(T, device=x.device))', '')], 'list': [('nn.ModuleList(Block(C, H) for _ in range(layers))', '[Block(C, H) for _ in range(layers)]')],
         'softmax': [('self.head(self.ln_f(h))', 'self.head(self.ln_f(h)).softmax(dim=-1)')], 'tie': [('        self.head.weight = self.tok.weight     # tied (lesson 4)\n', '')],
         'start': [('self.apply(small_start)', 'pass'), ('nn.init.normal_(p, 0.0, 0.02 / (2 * layers) ** 0.5)', 'pass')], 'gelu': [('F.gelu(self.fc(x))', 'F.gelu(self.fc(x), approximate="tanh")')]}


def make(kind='right', V=43, seed=0):
    s = SRC
    for a, b in WRONG[kind]:
        assert a in s, a; s = s.replace(a, b)
    ns = {}; exec(compile(s, kind, 'exec'), ns); torch.manual_seed(seed); return ns['GPT'](V)


def program(name, *change):
    src = open(f'{H}/code/{name}.py').read()
    for a, b in change:
        assert src.count(a) == 1, (name, a); src = src.replace(a, b)
    say, r, t = io.StringIO(), {}, time.time()
    try:
        with contextlib.redirect_stdout(say): exec(compile(src, name + '.py', 'exec'), {'__name__': '__main__'})
    except Exception as e: r['error'] = type(e).__name__ + ': ' + str(e).strip()
    r['out'] = say.getvalue().rstrip('\n'); print(name, round(time.time() - t, 1), 's', r, flush=True); return r


import page
def fit(model, steps, get, seen=()):
    opt = page.optimiser_for(model); L = []; got = {}
    for s in range(steps):
        x, y = get(s); l = page.loss_of(model, x, y); l.backward(); opt.step(); opt.zero_grad(); L.append(l.item())
        if s + 1 in seen: got[s + 1] = seen[s + 1](model)
    return L, got


if what == 'programs':
    D['torch'], D['python'] = torch.__version__, sys.version.split()[0]
    D['programs'] = {n: program(n) for n in ('shapes', 'heads', 'byhand', 'first', 'count', 'peek', 'byheart', 'same', 'write', 'proofs', 'where')}
    import model as M
    a, b = make(), M.make_model(); D['world'] = {'names': list(a.state_dict()) == list(b.state_dict()), 'weights': all(torch.equal(p, q) for p, q in zip(a.state_dict().values(), b.state_dict().values())),
        'batch': all(torch.equal(p, q) for s in range(20) for p, q in zip(page.batch(s), M.get_batch(M.GPTConfig(), s)))}
    D['tensors'] = [len(list(a.parameters())), len(a.state_dict())]
    D['parts'] = {n: sum(p.numel() for p in m.parameters()) for n, m in a.named_modules() if n}
    with torch.no_grad(): D['long window'] = None; 
    try: a(torch.zeros(1, 65, dtype=torch.long))
    except Exception as e: D['long window'] = type(e).__name__ + ': ' + str(e)
    try: make('heads, by view')(page.batch(0)[0])
    except Exception as e: D['by view'] = type(e).__name__ + ': ' + str(e)
    s = torch.randn(5, 43); y = torch.tensor([3, -100, 7, -100, 1]); k = y != -100; D['-100'] = torch.equal(F.cross_entropy(s, y), F.cross_entropy(s[k], y[k]))
    D['window'] = ''.join(page.chars[i] for i in page.batch(0)[0][0])
    D['lines'] = [len(SRC.rstrip().split('\n')), sum(bool(l.strip()) for l in SRC.split('\n'))]

if what == 'proofs':
    import same
    with contextlib.redirect_stdout(io.StringIO()):
        import transformers; transformers.logging.set_verbosity_error()
    D['transformers'] = transformers.__version__
    X, Y = page.batch(0)
    def peek(m):
        """64 x 64: the largest change of a score at each place when one character is changed."""
        x = X[:1]; rows = []
        with torch.no_grad():
            a = m(x)
            for p in range(64):
                z = x.clone(); z[0, p] = (z[0, p] + 1) % 43; rows.append((a - m(z)).abs().amax(2)[0].tolist())
        return rows
    def ref(m, x, act='gelu', impl='eager', noturn=False, dt=torch.float32):
        with contextlib.redirect_stdout(io.StringIO()): r = same.reference(m.float(), 43)
        if act != 'gelu' or impl != 'eager':
            c = transformers.GPT2Config(vocab_size=43, n_positions=64, n_embd=256, n_layer=4, n_head=4, activation_function=act, attn_implementation=impl, bos_token_id=0, eos_token_id=0)
            q = transformers.GPT2LMHeadModel(c).eval(); q.load_state_dict(r.state_dict()); r = q
        if noturn:
            for b in r.transformer.h: b.attn.c_proj.weight = torch.nn.Parameter(b.attn.c_proj.weight.T.clone())
        with torch.no_grad(): v = (m.to(dt)(x) - r.to(dt)(x).logits).abs().max().item()
        m.float(); return v
    for k in WRONG:
        if k in ('heads, by view',): continue
        m = make(k); n = sum(p.numel() for p in m.parameters()); r = D[k] = {'numbers': n}
        l = page.loss_of(m, X, Y); r['first loss'] = f4(l.item()); r['largest score'] = f4(m(X).abs().max().item()); l.backward(); r['no slope'] = [a for a, p in m.named_parameters() if p.grad is None]; m.zero_grad()
        g = peek(m); mv = [[q for q in range(64) if row[q] > 1e-5] for row in g]; r['moved by 63'] = len(mv[63]); r['moved by 0'] = mv[0]; r['peeks'] = any(q < p for p in range(64) for q in mv[p]); r['only and all later'] = all(mv[p] == list(range(p, 64)) for p in range(64))
        r['earlier exactly equal'] = all(row[q] == 0 for p, row in enumerate(g) for q in range(p)); r['smallest wanted change'] = min(row[q] for p, row in enumerate(g) for q in range(p, 64)); r['largest earlier change by 63'] = max(g[63][:63])
        if k in ('right', 'mask', 'heads'): r['map'] = [[float(f'{v:.2g}') for v in row] for row in g]
        try: r['reference'] = [ref(m, X), ref(m, X, dt=torch.float64)]
        except Exception as e: r['reference'] = str(e)[:160]
        L, _ = fit(m, 300, lambda s: (X, Y)); r['by heart'] = [f4(L[i]) for i in (0, 50, 299)]; r['curve'] = [round(v, 3) for v in L[::10] + L[-1:]]
        print(k, {a: b for a, b in r.items() if a != 'map'}, flush=True)
    # the reference more closely: batches, starts, trained weights, settings
    q = []
    for seed in range(5):
        m = make(seed=seed)
        for s in range(4): q.append((ref(m, page.batch(s)[0]), ref(m, page.batch(s)[0], dt=torch.float64)))
    D['reference, 20 cases'] = [max(a for a, _ in q), max(b for _, b in q), min(a for a, _ in q)]
    m = make(); L, _ = fit(m, 300, page.batch); D['page'] = {i: f4(L[i]) for i in (0, 1, 100, 299)}
    D['reference, trained'] = [ref(m, X), ref(m, X, dt=torch.float64), m(X).abs().max().item()]
    m = make(); D['gelu_new'] = [ref(m, X, 'gelu_new'), ref(m, X, 'gelu_new', dt=torch.float64)]; D['not turned'] = [ref(m, X, noturn=True), ref(m, X, noturn=True, dt=torch.float64)]; D['sdpa'] = [ref(m, X, impl='sdpa'), ref(m, X, impl='sdpa', dt=torch.float64)]
    D['starts'] = {k: [f4(page.loss_of(make(k, seed=s), X, Y).item()) for s in range(5)] for k in ('right', 'start')}
    # where do ours and theirs part? after the look-up and after each block
    def stages(m):
        out = []; hooks = [b.register_forward_hook(lambda a, i, o: out.append(o)) for b in m.blocks]; m(X); [h.remove() for h in hooks]; return [m.tok(X) + m.pos(torch.arange(64))] + out
    for k in ('right', 'heads'):
        m = make(k)
        with contextlib.redirect_stdout(io.StringIO()): r = same.reference(m, 43)
        with torch.no_grad(): a = stages(m); hs = r(X, output_hidden_states=True).hidden_states; D['stages, ' + k] = [(p - t).abs().max().item() for p, t in zip(a[:4], hs[:4])]

if what == 'book':
    import book, write
    n = (len(book.val_ids) - 1) // 64 * 64; vx, vy = book.val_ids[:n].view(-1, 64), book.val_ids[1:n + 1].view(-1, 64)
    for k in ('right', 'mask', 'heads', 'places'):
        gen = torch.Generator().manual_seed(0); m = make(k, 65); b0 = book.evaluate(m)
        L, got = fit(m, 600, lambda s: book.batch(gen), {i: book.evaluate for i in (100, 200, 300, 400, 500, 600)}); r = D[k] = {'numbers': sum(p.numel() for p in m.parameters()), 'validation': {0: b0, **got}, 'training, last 50': f4(sum(L[-50:]) / 50)}
        with torch.no_grad(): s = m(vx); r['by place'] = [round(v, 3) for v in F.cross_entropy(s.reshape(-1, 65), vy.reshape(-1), reduction='none').view(-1, 64).mean(0).tolist()]
        torch.manual_seed(0); r['text'] = write.write(m, 'Alice ', 200)
        if k == 'right':
            torch.manual_seed(0); x = torch.tensor([[book.chars.index(c) for c in 'Alice ']]); st = []
            with torch.no_grad():
                for _ in range(8):
                    p = m(x[:, -64:])[:, -1].softmax(-1); new = torch.multinomial(p, 1); v, i = p[0].topk(5); st.append({'text': ''.join(book.chars[j] for j in x[0]), 'top': [[book.chars[j], round(u, 3)] for j, u in zip(i.tolist(), v.tolist())], 'drawn': book.chars[new.item()], 'p': round(p[0, new.item()].item(), 3)}); x = torch.cat([x, new], 1)
            r['steps'] = st; x = torch.tensor([[book.chars.index(c) for c in 'Alice ']])
            with torch.no_grad():
                for _ in range(200): x = torch.cat([x, m(x[:, -64:])[:, -1].argmax(-1, keepdim=True)], 1)
            r['highest'] = ''.join(book.chars[i] for i in x[0])
        print(k, r, flush=True)
    # the model that knows only the page, on later pages of the book (the world's 290 windows)
if what == 'seeds':
    import book
    for seed in range(5):
        for k in ('right', 'heads'):
            gen = torch.Generator().manual_seed(seed); m = make(k, 65, seed); fit(m, 600, lambda s: book.batch(gen)); D.setdefault(k, []).append(f4(book.evaluate(m))); print(seed, k, D[k][-1], flush=True)
if what == 'repair':
    R = [('list', 'self.blocks = [Block(256, 4) for _ in range(4)]', 'self.blocks = nn.ModuleList(Block(256, 4) for _ in range(4))'), ('softmax', '(self.ln_f(h)).softmax(dim=-1)', '(self.ln_f(h))'), ('clear', '    optimiser.step()\n', '    optimiser.step()\n    optimiser.zero_grad()\n'),
         ('split', '    start = torch.randint(len(ids) - 64, (8,), generator=gen)\n', '    start = torch.randint(len(ids) - len(val_ids) - 64, (8,), generator=gen)\n')]
    D['as it is'] = program('problem')['out']; done = []
    for n, a, b in R: done.append((a, b)); D['then ' + n] = program('problem', *done)['out']
    for i, (n, *_) in enumerate(R): D['all but ' + n] = program('problem', *[(a, b) for j, (_, a, b) in enumerate(R) if j != i])['out']
if what == 'extra':
    # PyTorch's own start without the tie; and the loss at the last place of a short text, as in writing
    WRONG['start, no tie'] = WRONG['start'] + WRONG['tie']; X, Y = page.batch(0)
    with torch.no_grad(): D['start, no tie'] = [[f4(page.loss_of(m, X, Y).item()), f4(m(X).abs().max().item())] for m in (make('start, no tie', seed=s) for s in range(5))]
    import book
    n = (len(book.val_ids) - 1) // 64 * 64; vx, vy = book.val_ids[:n].view(-1, 64), book.val_ids[1:n + 1].view(-1, 64)
    for k in ('right', 'mask', 'heads'):
        gen = torch.Generator().manual_seed(0); m = make(k, 65); fit(m, 600, lambda s: book.batch(gen))
        with torch.no_grad(): D['cut, ' + k] = {'windows': len(vx), 'validation': f4(book.evaluate(m)), 'last': {t: f4(F.cross_entropy(m(vx[:, :t])[:, -1], vy[:, t - 1]).item()) for t in (1, 6, 16, 32, 48, 64)}}
    print(json.dumps(D), flush=True)
if what == 'round1':
    # correct heads with a short view, 600 steps; what a model with softmax twice says; the least loss one batch allows; a mask test that cannot see; the other gelu after training
    import book
    CALL = 'y = F.scaled_dot_product_attention(q, k, v, is_causal=True)'
    SEE = 'i = torch.arange(T); y = F.scaled_dot_product_attention(q, k, v, attn_mask=(i[:, None] >= i) & (%s))'
    WRONG['last 16'] = [(CALL, SEE % 'i[:, None] - i < 16')]; WRONG['same quarter'] = [(CALL, SEE % 'i[:, None] // 16 == i // 16')]
    for k in ('last 16', 'same quarter'):
        for seed in range(3):
            gen = torch.Generator().manual_seed(seed); m = make(k, 65, seed); fit(m, 600, lambda s: book.batch(gen)); D.setdefault(k, []).append(f4(book.evaluate(m))); print(k, D[k], flush=True)
    X, Y = page.batch(0); m = make('softmax'); r = D['softmax twice'] = {}
    def says(m):
        with torch.no_grad(): p = m(X)
        top, i = p.max(-1); ch = [page.chars[j] for j in i.flatten().tolist()]; return {'loss': round(page.loss_of(m, X, Y).item(), 4), 'least largest probability': round(top.min().item(), 5), 'median': round(top.median().item(), 5), 'right of 512': int((i == Y).sum()), 'says': {c: ch.count(c) for c in set(ch)}}
    L, got = fit(m, 1500, lambda s: (X, Y), {s: says for s in (50, 100, 300, 1000, 1500)}); r.update(got)
    m = make('softmax'); fit(m, 300, lambda s: (X, Y)); l = page.loss_of(m, X, Y); l.backward(); a = max(p.grad.abs().max().item() for p in m.parameters()); m = make(); page.loss_of(m, X, Y).backward(); r['largest slope after 300 steps, and of the right model at the start'] = [a, max(p.grad.abs().max().item() for p in m.parameters())]
    def floor(see):
        from collections import Counter, defaultdict
        c = defaultdict(Counter)
        for w, a in zip(X.tolist(), Y.tolist()):
            for t in range(64): c[(t, tuple(w[see(t):t + 1]))][a[t]] += 1
        return -sum(n * math.log(n / sum(q.values())) for q in c.values() for n in q.values()) / 512
    D['least possible loss'] = {'A': floor(lambda t: 0), 'C': floor(lambda t: t // 16 * 16)}
    def moves(m, p):
        with torch.no_grad(): z = X[:1].clone(); z[0, p] = (z[0, p] + 1) % 43; return ((m(X[:1]) - m(z)).abs().amax(2)[0] > 1e-5).nonzero()[:, 0].tolist()
    m = make('mask')
    for b in m.blocks: torch.nn.init.zeros_(b.attn.proj.weight)
    D['no mask, last table 0'] = {'at the start': [moves(m, 63), moves(m, 0)]}; fit(m, 1, page.batch); D['no mask, last table 0']['after one step'] = [len(moves(m, 63)), len(moves(m, 0))]
    import same
    m = make(); fit(m, 300, page.batch)
    with contextlib.redirect_stdout(io.StringIO()): r = same.reference(m, 43)
    import transformers
    c = transformers.GPT2Config(vocab_size=43, n_positions=64, n_embd=256, n_layer=4, n_head=4, activation_function='gelu_new', attn_implementation='eager', bos_token_id=0, eos_token_id=0)
    q = transformers.GPT2LMHeadModel(c).eval(); q.load_state_dict(r.state_dict())
    with torch.no_grad(): D['gelu_new, trained'] = [(m(X) - q(X).logits).abs().max().item(), (m.double()(X) - q.double()(X).logits).abs().max().item()]
    gen = torch.Generator().manual_seed(0); m = make('mask', 65); fit(m, 600, lambda s: book.batch(gen)); n = (len(book.val_ids) - 1) // 64 * 64
    with torch.no_grad(): p = (-F.cross_entropy(m(book.val_ids[:n].view(-1, 64)).reshape(-1, 65), book.val_ids[1:n + 1], reduction='none')).exp()
    D['B, right character'] = {'median': p.median().item(), 'share above 0.9': (p > .9).float().mean().item()}
    # the small example of section 3
    q, k, v = (torch.tensor(t, dtype=torch.float32) for t in ([[2, 0], [1, 2], [0, 2]], [[1, 0], [0, 1], [1, 1]], [[10, 0], [20, 10], [30, 20]]))
    D['small example'] = {'with': F.scaled_dot_product_attention(q[None], k[None], v[None], is_causal=True)[0].tolist(), 'without': F.scaled_dot_product_attention(q[None], k[None], v[None])[0].tolist()}
    n = torch.arange(12).view(3, 4); w = n.reshape(2, 3, 2); D['wrong way in and back'] = torch.equal(w.reshape(3, 4), n); D['four quarters'] = torch.equal(torch.arange(64 * 256).reshape(4, 64, 64)[1].flatten(), torch.arange(64 * 256).view(64, 256)[16:32].flatten())
    print(json.dumps({k: v for k, v in D.items()}), flush=True)
if what == 'round2':
    X, Y = page.batch(0)
    # softmax twice, five starts; its own largest slope at the start
    r = D['softmax twice'] = {'after 300': [], 'after 1500': [], 'right of 512': []}
    m = make('softmax'); page.loss_of(m, X, Y).backward(); r['largest slope at the start'] = max(p.grad.abs().max().item() for p in m.parameters())
    see = lambda m: [f4(page.loss_of(m, X, Y).item()), int((m(X).argmax(-1) == Y).sum())]
    for seed in range(5):
        m = make('softmax', seed=seed); _, got = fit(m, 1500, lambda s: (X, Y), {300: see, 1500: see}); r['after 300'].append(got[300][0]); r['right of 512'].append(got[300][1]); r['after 1500'].append(got[1500][0]); print(seed, got, flush=True)
    # which places the scores of one place depend on
    def needs(m, t):
        out = []
        with torch.no_grad():
            a = m(X[:1])[0, t]
            for p in range(64): z = X[:1].clone(); z[0, p] = (z[0, p] + 1) % 43; out += [p] if (m(z)[0, t] - a).abs().max() > 1e-5 else []
        return out
    D['needs'] = {k: {t: needs(make(k), t) for t in (0, 1, 15, 16, 17, 63)} for k in ('right', 'heads')}
    # the blocks in a Python list, one batch by heart: what is learned
    m = make('list'); a = [p.clone() for b in m.blocks for p in b.parameters()]; own = {n: p.clone() for n, p in m.named_parameters()}; L, _ = fit(m, 300, lambda s: (X, Y))
    D['list by heart'] = {'loss': f4(L[-1]), 'blocks unchanged': all(torch.equal(p, q) for p, q in zip(a, [p for b in m.blocks for p in b.parameters()])), 'learned': [n for n, p in m.named_parameters() if not torch.equal(p, own[n])]}
    # the small example of section 3: 3 places, 4 numbers, 2 heads
    def small(x, right):
        cut = (lambda t: t.view(3, 2, 2).transpose(0, 1)) if right else (lambda t: t.view(2, 3, 2)); torch.manual_seed(0); q, k, v = (cut(x @ torch.randn(4, 4)) for _ in range(3)); y = F.scaled_dot_product_attention(q, k, v, is_causal=True); return y.transpose(0, 1).reshape(3, 4) if right else y.reshape(3, 4)
    x = torch.randn(3, 4)
    def seen(right):
        out = {}
        for p in range(3): z = x.clone(); z[p] += 1; out[p] = ((small(x, right) - small(z, right)).abs().amax(1) > 1e-6).nonzero()[:, 0].tolist()
        return out
    D['small example, who moves'] = {'right': seen(True), 'wrong': seen(False)}; D['gelu'] = F.gelu(torch.tensor([-1., 1.])).tolist()
    # C with short texts, all lengths
    import book
    n = (len(book.val_ids) - 1) // 64 * 64; vx, vy = book.val_ids[:n].view(-1, 64), book.val_ids[1:n + 1].view(-1, 64); z = {}
    for k in ('right', 'heads'):
        gen = torch.Generator().manual_seed(0); m = make(k, 65); fit(m, 600, lambda s: book.batch(gen))
        with torch.no_grad(): z[k] = [f4(F.cross_entropy(m(vx[:, :t])[:, -1], vy[:, t - 1]).item()) for t in range(1, 65)]
    D['last place, lengths 1 to 64'] = z; print(json.dumps(D), flush=True)
if what == 'longer':
    import book
    if os.path.exists(H + '/out/longer.json'): D = json.load(open(H + '/out/longer.json'))   # goes on with the next seed
    for seed in range(len(D.get('heads', [])), 5):
        for k in ('right', 'heads'):
            gen = torch.Generator().manual_seed(seed); m = make(k, 65, seed); _, got = fit(m, 3000, lambda s: book.batch(gen), {i: book.evaluate for i in (600, 900, 1200, 2000, 3000)}); D.setdefault(k, []).append({i: f4(x) for i, x in got.items()}); print(seed, k, D[k][-1], flush=True)
os.makedirs(H + '/out', exist_ok=True)
if what == 'join':
    for n in ('programs', 'proofs', 'book', 'seeds', 'repair', 'extra', 'longer', 'round1', 'round2'): D[n] = json.load(open(f'{H}/out/{n}.json'))
    json.dump(D, open(H + '/l7.json', 'w'), separators=(',', ':'))
else: json.dump(D, open(f'{H}/out/{what}.json', 'w'), indent=1)
shutil.rmtree(work)
