"""What the text of lesson 24 states beside its programs (one process, CPU, 4 threads, torch 2.16.0; about four minutes): python -B more.py <folder with gpt.py, page.py, alice.txt, unequal.py>; writes more.json.
first losses in full digits for changed settings, a straight-line plan over 10,000 steps, the clip with AdamW's small extra divided as well; what a hook before the update sees in Lightning; LoRA against all numbers; a training with unequal pieces, both means, five starts."""
import contextlib, io, json, logging, os, sys, torch, torch.nn.functional as F, warnings; logging.disable(logging.WARNING); warnings.filterwarnings('ignore'); H = os.path.dirname(os.path.abspath(__file__)); os.chdir(sys.argv[1]); sys.path.insert(0, '.'); torch.set_num_threads(4)
from gpt import GPT; from page import *
FIX = [batch(10000 + i) for i in range(4)]; R = {}
def new(seed=0): torch.manual_seed(seed); m = GPT(len(chars)); return m, optimiser_for(m)
def probe(m):
    with torch.no_grad(): return sum(loss_of(m, *b).item() for b in FIX) / 4
norm = lambda m: torch.nn.utils.get_total_norm([p.grad for p in m.parameters()]).item()
def first(n=4, clip=None, wd=(.1, 0.), sched=None, eps0=False):
    m, o = new(); L = []; Z = []; G = []
    for g, w in zip(o.param_groups, wd): g['weight_decay'] = w
    for s in range(n):
        l = loss_of(m, *batch(s)); l.backward(); L.append(l.item()); G.append(norm(m)); k = G[-1]
        if clip: torch.nn.utils.clip_grad_norm_(m.parameters(), clip)
        for g in o.param_groups: g['lr'] = 6e-4 * (sched(s) if sched else 1); g['eps'] = 1e-8 / k if eps0 and s == 0 else 1e-8
        Z.append(o.param_groups[0]['lr']); o.step(); o.zero_grad()
    return {'loss': L, 'step size': Z, 'length': G}
R['first'] = {'own': first(150), 'clip': first(clip=1.), 'clip, small extra divided too': first(clip=1., eps0=True), 'no decay': first(wd=(0., 0.)), 'decay on all': first(wd=(.1, .1)), 'straight line over 10000': first(150, sched=lambda s: 1 - s / 10000)}
import lightning as L_
class Lit(L_.LightningModule):
    def __init__(s): super().__init__(); s.g = new()[0]; s.pre = []; s.on = []
    def training_step(s, p, i): return loss_of(s.g, *p)
    def configure_optimizers(s):
        o = optimiser_for(s.g); o.register_step_pre_hook(lambda *a: s.pre.append(None if next(s.g.parameters()).grad is None else round(norm(s.g), 2))); return o
    def on_before_optimizer_step(s, o): s.on.append(round(norm(s.g), 2))
with contextlib.redirect_stdout(io.StringIO()):
    m = Lit(); L_.Trainer(max_steps=3, accelerator='cpu', logger=False, enable_checkpointing=False, enable_progress_bar=False, enable_model_summary=False).fit(m, torch.utils.data.DataLoader([batch(s) for s in range(3)], batch_size=None))
class Clip(Lit):
    def __init__(s): super().__init__(); s.after = []
    def configure_gradient_clipping(s, o, gradient_clip_val=None, gradient_clip_algorithm=None): s.clip_gradients(o, gradient_clip_val, gradient_clip_algorithm); s.after.append(round(norm(s.g), 2))
with contextlib.redirect_stdout(io.StringIO()):
    c = Clip(); L_.Trainer(max_steps=3, accelerator='cpu', gradient_clip_val=1.0, logger=False, enable_checkpointing=False, enable_progress_bar=False, enable_model_summary=False).fit(c, torch.utils.data.DataLoader([batch(s) for s in range(3)], batch_size=None))
R['Lightning with its clip, on_before_optimizer_step'] = c.on; R['Lightning with its clip, after clip_gradients'] = c.after
R['Lightning, hook before the update'] = m.pre; R['Lightning, on_before_optimizer_step'] = m.on
# LoRA: 150 steps with all numbers, then 100 more, with all or with LoRA
from peft import LoraConfig, get_peft_model
R['LoRA'] = []
for seed in range(3):
    m, o = new(seed)
    for s in range(150): loss_of(m, *batch(s)).backward(); o.step(); o.zero_grad()
    state = {k: v.clone() for k, v in m.state_dict().items()}; row = [probe(m)]
    for lora in (False, True):
        m, o = new(seed); m.load_state_dict(state); o = optimiser_for(m)
        if lora: torch.manual_seed(seed); m = get_peft_model(m, LoraConfig(r=8, target_modules=['qkv', 'proj', 'fc'])); o = optimiser_for(m.train()); o = torch.optim.AdamW([p for p in m.parameters() if p.requires_grad], lr=6e-4)
        for s in range(150, 250): loss_of(m, *batch(s)).backward(); o.step(); o.zero_grad()
        row.append(probe(m))
    R['LoRA'].append(row)
# pieces of unequal lengths for 150 steps: every window is cut to a length from 4 to 64
def cut(s):
    x, y = batch(s); g = torch.Generator().manual_seed(s); n = [4 if torch.rand(1, generator=g) < .5 else 64 for _ in range(4)]
    for k in range(4):
        for r in (2 * k, 2 * k + 1): y[r, n[k]:] = -100
    return x, y
R['unequal pieces'] = {'mean of means': [], 'sum / count': [], 'first 4 counts': [[int((cut(s)[1][i:i + 2] != -100).sum()) for i in range(0, 8, 2)] for s in range(2)]}
for seed in range(5):
    for name in ('mean of means', 'sum / count'):
        m, o = new(seed)
        for s in range(150):
            x, y = cut(s); N = (y != -100).sum()
            for i in range(0, 8, 2):
                q = F.cross_entropy(m(x[i:i + 2]).flatten(0, 1), y[i:i + 2].flatten(), reduction='sum' if name[0] == 's' else 'mean'); (q / N if name[0] == 's' else q / 4).backward()
            o.step(); o.zero_grad()
        R['unequal pieces'][name].append(probe(m))
json.dump(R, open(H + '/more.json', 'w'), indent=1)
for k, v in R['first'].items(): print(f'{k:32}', [f'{x:.6f}' for x in v['loss'][:4]], f"{v['loss'][-1]:.4f}", v['step size'][:3])
print({k: v for k, v in R.items() if k != 'first'})
