"""What stays in memory for one kept row of the small GPT's scores, on the CPU. Prints JSON.
  python -B gpt_kept.py > gpt_kept.json      (needs the course's world, its stages/ and ../../../src/model on PYTHONPATH)
Counted: every storage that a kept row or a tensor saved by a record still alive leads to, each once; the model's own weights are left out."""
import ctypes, gc, json, torch, weakref
from model import GPTConfig, make_model, get_batch
torch.set_num_threads(4); assert torch.__version__.startswith('2.16.0')
cfg = GPTConfig(); model = make_model(cfg); own = {p.untyped_storage().data_ptr() for p in [*model.parameters(), *model.buffers()]}
HOW = {'scores[0, 0]': lambda s: s[0, 0], '.clone()': lambda s: s[0, 0].clone(), '.detach()': lambda s: s[0, 0].detach(), '.detach().clone()': lambda s: s[0, 0].detach().clone()}
LOSS = {'loss': lambda s, l: l, 'loss.item()': lambda s, l: l.item()}
keep = lambda how, s, l: LOSS[how](s, l) if how in LOSS else HOW[how](s)


class Box:
    def __init__(self, t): self.t = t


def run(how, back, n=3):
    live, kept = weakref.WeakSet(), []
    def pack(t): b = Box(t.detach()); live.add(b); return b
    for step in range(n):
        x, y = get_batch(cfg, step=step)
        with torch.autograd.graph.saved_tensors_hooks(pack, lambda b: b.t): scores, loss = model(x, y)
        kept.append(keep(how, scores, loss))
        if back: loss.backward(); model.zero_grad()
        shape = list(scores.shape); del scores, loss, x, y
    st = {t.untyped_storage().data_ptr(): t.untyped_storage().nbytes() for t in [k for k in kept if torch.is_tensor(k)] + [b.t for b in live]}
    total = sum(v for k, v in st.items() if k not in own); assert total % n == 0, total
    return total // n, shape


class Info(ctypes.Structure): _fields_ = [(k, ctypes.c_size_t) for k in 'arena ordblks smblks hblks hblkhd usmblks fsmblks uordblks fordblks keepcost'.split()]
libc = ctypes.CDLL('libc.so.6'); libc.mallinfo2.restype = Info


def malloced(how, n=50):                    # everything malloc has given out, tensors or not: what a kept row holds after backward()
    kept, at = [], []
    for step in range(n + 10):
        x, y = get_batch(cfg, step=step); scores, loss = model(x, y); kept.append(keep(how, scores, loss)); loss.backward(); model.zero_grad(set_to_none=False); del scores, loss, x, y
        if step in (9, n + 9): gc.collect(); i = libc.mallinfo2(); at.append(i.uordblks + i.hblkhd)
    return round((at[1] - at[0]) / n)


out = {f'{h} | {"after backward" if b else "no backward"}': run(h, b)[0] for h in [*HOW, *LOSS] for b in (False, True)}
print(json.dumps({'scores shape': run('.detach()', True)[1], 'bytes per batch': out, 'malloc per batch, after backward': {h: malloced(h) for h in [*HOW, *LOSS]}}, indent=1))
