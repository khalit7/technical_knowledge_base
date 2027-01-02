"""wd_sweep.py <seed> <wd>: retrain the world's modular-addition model (src/world/modadd.py's ModAdd, data, recipe:
AdamW lr 1e-3, betas (0.9, 0.98), 10-step warmup, full batch on the same 3,830 pairs) with another weight decay, on CPU,
for 40,000 steps (device from DEV, default cpu; the world's runs used cuda), logging accuracy and loss every 50 steps. Nothing is written to the world; output out/wd_<wd>_seed<seed>.json.
Used for section 7's question: does weaker weight decay grok later? (Nanda et al. 5.3 say yes; their Appendix D.1 numbers disagree.)"""
import json, os, sys, time, torch
from fourier import modadd, HERE
seed, wd = int(sys.argv[1]), float(sys.argv[2]); torch.set_num_threads(int(os.environ.get('THREADS', '2')))
DEV = os.environ.get('DEV', 'cpu'); os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8'); torch.use_deterministic_algorithms(True)
torch.manual_seed(seed); m = modadd.ModAdd()
opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=wd, betas=(0.9, 0.98))
sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda st: min(st / 10, 1.0))
m = m.to(DEV); opt_dev = DEV
toks, lab, tr, te = modadd.data(DEV, 0.3); log = []; t0 = time.time()
# check: at step 0 the weights equal the world's seed checkpoint (same init)
w0 = modadd.load(seed, 0); assert all(torch.equal(a.cpu(), b) for a, b in zip(m.state_dict().values(), w0.state_dict().values()))
for step in range(40001):
    if step % 50 == 0:
        with torch.no_grad():
            ltr, atr = modadd.loss_acc(m, toks[tr], lab[tr]); lte, ate = modadd.loss_acc(m, toks[te], lab[te])
        wsq = sum((p.double() ** 2).sum().item() for p in m.parameters())
        log.append([step, ltr.item(), lte.item(), atr.item(), ate.item(), round(wsq, 1)])
        if step % 5000 == 0: print(seed, wd, step, log[-1], f'{time.time() - t0:.0f}s', flush=True)
    if step == 40000: break
    l, _ = modadd.loss_acc(m, toks[tr], lab[tr]); opt.zero_grad(set_to_none=True); l.backward(); opt.step(); sch.step()
first = lambda thr: next((r[0] for r in log if r[4] >= thr), None)
json.dump(dict(seed=seed, wd=wd, cols=['step', 'train_loss', 'test_loss', 'train_acc', 'test_acc', 'sum_sq_weights'], log=log,
               test_acc_0_5=first(0.5), test_acc_0_99=first(0.99), final=log[-1], seconds=round(time.time() - t0)),
          open(os.path.join(HERE, 'out', f'wd_{wd:g}_seed{seed}_{DEV}.json'), 'w'))
print('done', seed, wd, first(0.5), first(0.99), log[-1])
