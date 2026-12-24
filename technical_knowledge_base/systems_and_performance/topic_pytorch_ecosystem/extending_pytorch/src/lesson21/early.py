"""When does the wrong rule harm in the norm? The small GPT with RMSNorm on the book, 300 steps, seeds 0 to 3 (AdamW, one thread, four processes). python -B early.py (a few minutes) writes early.json.
Rules: right; wrong (half slopes through the squares); right for 100 steps, then wrong; wrong for 50 steps, then right. For right and wrong also: at each of the first 100 steps, how alike the directions of all places are before the last norm (length of the mean of the arrows, each of length 1: 1 = all the same), their size and the loss. Also the loss of a model that knows only how often each character occurs. Idea: the expert review of 2026-12-24."""
import json, os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(H + '/../../..')
if len(sys.argv) == 1:
    tmp = tempfile.mkdtemp()
    for d in (T + '/a_small_gpt/src/lesson7/code', H + '/code', H):
        for f in os.listdir(d):
            if f.endswith('.py'): shutil.copy(f'{d}/{f}', tmp)
    shutil.copy(T + '/src/model/data.txt', tmp + '/alice.txt'); shutil.copy(T + '/src/world/book.txt', tmp)
    ps = [subprocess.Popen(['nice', '-n', '15', sys.executable, '-B', 'early.py', s], cwd=tmp, env={**os.environ, 'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '1'}, stdout=subprocess.PIPE, text=True) for s in '0123']
    rows = [json.loads(l) for p in ps for l in p.communicate()[0].splitlines()]; assert len(rows) == 17, len(rows)
    json.dump(rows, open(H + '/early.json', 'w'), indent=0); print(*rows, sep='\n'); sys.exit()
import torch, book, page; from norm import norm_gpt
torch.set_num_threads(1); seed = int(sys.argv[1]); K = [2]
class Sq(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x): ctx.save_for_backward(x); return x * x
    @staticmethod
    def backward(ctx, g): return K[0] * g * ctx.saved_tensors[0]
if seed == 0:
    n = torch.bincount(book.train_ids, minlength=65).float() + 1; print(json.dumps({'letters only': round(-(n / n.sum()).log()[book.val_ids].mean().item(), 3)}), flush=True)
for name, first, then, at in (('right', 2, 2, 0), ('wrong', 1, 1, 0), ('right 100, then wrong', 2, 1, 100), ('wrong 50, then right', 1, 2, 50)):
    m = norm_gpt(Sq.apply, 65, seed); opt = page.optimiser_for(m); gen = torch.Generator().manual_seed(seed); x = []; S = []
    m.ln_f.register_forward_pre_hook(lambda mod, a: x.append(a[0].detach()))
    for step in range(300):
        K[0] = first if step < at else then; x.clear(); l = page.loss_of(m, *book.batch(gen)); l.backward(); opt.step(); opt.zero_grad()
        if step < 100: S.append([round(torch.nn.functional.normalize(x[0], dim=-1).mean((0, 1)).norm().item(), 3), round(x[0].square().mean().sqrt().item(), 2), round(l.item(), 3)])
    r = {'seed': seed, 'rule': name, 'loss': round(book.evaluate(m), 4), 'size': round(x[-1].square().mean().sqrt().item(), 2)}
    if not at: r['alike'], r['sizes'], r['train loss'] = map(list, zip(*S))
    print(json.dumps(r), flush=True)
