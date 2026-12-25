"""Section 7: what else is overwritten.  kept_more.py <mode> <steps before> [case ...]: six steps are looked at; each kept value is read after the last one and compared with the number taken at once.
One line for each case: right, wrong or error for the six kept values; for a sum: the sum and the true one."""
import json, sys, torch
from model import GPTConfig, get_batch, make_model
cfg = GPTConfig(); mode, before = sys.argv[1], int(sys.argv[2]); out = {}
KEEP = {'loss': lambda s, l: l, 'loss.detach()': lambda s, l: l.detach(), 'scores': lambda s, l: s, 'scores.detach()': lambda s, l: s.detach(), 'scores.argmax(-1)': lambda s, l: s.argmax(-1)}
for case in sys.argv[3:] or [*KEEP, 'total = 0', 'total = zeros', 'total = loss.detach()']:
    m = make_model(cfg, 'cuda'); opt = torch.optim.AdamW(m.parameters(), lr=6e-4); f = torch.compile(m, mode=mode)
    kept, true, total, summed = [], [], {'total = 0': 0, 'total = zeros': torch.zeros((), device='cuda')}.get(case), 0.
    try:
        for i in range(before + 6):
            x, y = get_batch(cfg, i, 'cuda'); s, l = f(x, y); l.backward(); opt.step(); opt.zero_grad()
            if i < before: continue
            summed += l.item()
            if case in KEEP: v = KEEP[case](s, l); kept.append(v); true.append(v.detach().clone())
            elif total is None: total = l.detach()
            else: total += l.detach()
        if case in KEEP:
            r = []
            for k, t in zip(kept, true):
                try: r.append('right' if torch.equal(k, t) else 'wrong')
                except RuntimeError: r.append('error')
            out[case] = r
        else: out[case] = [round(float(total), 4), round(summed, 4)]
    except RuntimeError as e: out[case] = 'error: ' + str(e)[:90]
    print(case, out[case], flush=True)
print('JSON ' + json.dumps(out))
