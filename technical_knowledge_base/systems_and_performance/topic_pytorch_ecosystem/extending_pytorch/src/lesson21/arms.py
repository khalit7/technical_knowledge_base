"""Why does the norm suffer from half slopes through the squares? The small GPT with RMSNorm, trained 300 steps on the book (AdamW, one thread) with five rules, seeds 0 to 3. python -B arms.py (about 10 minutes) writes arms.json.
right; squares (half slopes through the squares, everywhere); length (the right slopes, half as long at each norm); last (half squares in the last norm only); blocks (half squares in the norms of the blocks only). Idea and first runs: the expert review of 2026-12-24."""
import json, os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(H + '/../../..')
if len(sys.argv) == 1:
    tmp = tempfile.mkdtemp()
    for d in (T + '/a_small_gpt/src/lesson7/code', H + '/code', H):
        for f in os.listdir(d):
            if f.endswith('.py'): shutil.copy(f'{d}/{f}', tmp)
    shutil.copy(T + '/src/model/data.txt', tmp + '/alice.txt'); shutil.copy(T + '/src/world/book.txt', tmp)
    env = {**os.environ, 'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '1'}
    ps = [subprocess.Popen(['nice', '-n', '15', sys.executable, '-B', 'arms.py', s], cwd=tmp, env=env, stdout=subprocess.PIPE, text=True) for s in '0123']
    rows = [json.loads(l) for p in ps for l in p.communicate()[0].splitlines()]; assert len(rows) == 24, len(rows)
    json.dump(rows, open(H + '/arms.json', 'w'), indent=0); print(*rows, sep='\n'); sys.exit()
import torch, book, page, op_a, op_b; from norm import norm_gpt
torch.set_num_threads(1); seed = int(sys.argv[1])
class Half(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x): return x.view_as(x)
    @staticmethod
    def backward(ctx, g): return g / 2
def build(arm):
    m = norm_gpt(op_b.square if arm == 'squares' else op_a.square, 65, seed); inner = [n for b in m.blocks for n in (b.ln1, b.ln2)]
    for n in {'last': [m.ln_f], 'blocks': inner}.get(arm, []): n.square = op_b.square
    if arm == 'length':
        for n in inner + [m.ln_f]: n.register_forward_pre_hook(lambda mod, a: (Half.apply(a[0]),))
    return m
g = {}
for arm in ('right', 'squares'):
    m = build(arm); page.loss_of(m, *book.batch(torch.Generator().manual_seed(seed))).backward(); g[arm] = {n: p.grad for n, p in m.named_parameters()}
cos = lambda a, b: torch.nn.functional.cosine_similarity(a.flatten(), b.flatten(), 0).item(); flat = {k: torch.cat([x.flatten() for x in v.values()]) for k, v in g.items()}
print(json.dumps({'seed': seed, 'same direction, first batch': [round(cos(flat['right'], flat['squares']), 5), round(min(cos(g['right'][n], g['squares'][n]) for n in g['right']), 4)]}), flush=True)
for arm in ('right', 'squares', 'length', 'last', 'blocks'):
    m = build(arm); opt = page.optimiser_for(m); gen = torch.Generator().manual_seed(seed); size = []
    m.ln_f.register_forward_pre_hook(lambda mod, a: size.append(a[0].detach().square().mean().sqrt().item()))
    for step in range(300): l = page.loss_of(m, *book.batch(gen)); l.backward(); opt.step(); opt.zero_grad()
    last = size[-1]; print(json.dumps({'seed': seed, 'arm': arm, 'loss': round(book.evaluate(m), 4), 'size': round(last, 3)}), flush=True)
