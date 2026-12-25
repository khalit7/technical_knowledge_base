"""Two processes, three surprises (the third: a plan that is not registered starts again after loading) (run with torch.distributed.run, 2 processes, gloo): what Lightning does with the order of a loader that does not shuffle, and how far a step-size plan moves for one update if it is given to Accelerate's prepare. Rank 0 prints one line of JSON."""
import json, os, torch, lightning as L
from accelerate import Accelerator
from torch.optim.lr_scheduler import LambdaLR
from torch.utils.data import DataLoader
from gpt import GPT
from hf_parts import Windows
from page import chars, loss_of, optimiser_for
R = {}; W = Windows(60)
def rate(give):
    acc = Accelerator(cpu=True); torch.manual_seed(0); m = GPT(len(chars)); o = optimiser_for(m); p = LambdaLR(o, lambda s: min(1, (s + 1) / 10)); out = []
    m, o, dl = acc.prepare(m, o, DataLoader(W, batch_size=4))
    if give: p = acc.prepare(p)
    for k, q in enumerate(dl):
        if k == 3: break
        out.append(round(o.param_groups[0]['lr'], 9)); acc.backward(loss_of(m, q['input_ids'], q['labels'])); o.step(); p.step(); o.zero_grad()
    return out
R['step size, plan kept'] = rate(False); R['step size, plan given to prepare'] = rate(True)
def resume(keep):
    def new():
        acc = Accelerator(cpu=True); torch.manual_seed(0); m = GPT(len(chars)); o = optimiser_for(m); p = LambdaLR(o, lambda s: min(1, (s + 1) / 10)); m, o, dl = acc.prepare(m, o, DataLoader(W, batch_size=4))
        if keep: acc.register_for_checkpointing(p)
        return acc, m, o, p, list(dl)
    acc, m, o, p, B = new()
    def go(n):
        out = []
        for q in B[:n]: out.append(round(o.param_groups[0]['lr'], 9)); acc.backward(loss_of(m, q['input_ids'], q['labels'])); o.step(); p.step(); o.zero_grad()
        return out
    go(20); acc.save_state(f'kept_{keep}'); acc.wait_for_everyone(); acc, m, o, p, B = new(); acc.load_state(f'kept_{keep}'); return go(3)
R['step size after loading, plan not registered'] = resume(False); R['step size after loading, plan registered'] = resume(True)
class Lit(L.LightningModule):
    def __init__(s): super().__init__(); s.gpt = GPT(len(chars)); s.seen = []
    def training_step(s, q, i):
        for w in q['input_ids']: s.seen.append(next(k for k in range(len(W)) if torch.equal(W.x[k], w)))
        return loss_of(s.gpt, q['input_ids'], q['labels'])
    def configure_optimizers(s): return optimiser_for(s.gpt)
def order(**k):
    m = Lit(); t = L.Trainer(max_steps=2, accelerator='cpu', logger=False, enable_checkpointing=False, enable_progress_bar=False, enable_model_summary=False, **k); t.fit(m, DataLoader(W, batch_size=4)); s = t.train_dataloader.sampler
    return [m.seen, type(s).__name__, getattr(s, 'shuffle', None)]
R['Lightning, order, 2 processes'] = order(devices=2)
R['Lightning, order, 2 processes, own sampler'] = order(devices=2, use_distributed_sampler=False)
if os.environ['RANK'] == '0': print(json.dumps(R), flush=True)
