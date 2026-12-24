"""How many operator calls of the small GPT's forward pass are views, on the CPU. Prints JSON.
  python -B gpt_views.py > gpt_cpu.json      (needs the course's world, its stages/ and ../../../src/model on PYTHONPATH)
A call counts as a view when its result has the storage of its first tensor argument and it did not write into it (its schema says so)."""
import json, torch
from collections import Counter
from torch.utils._python_dispatch import TorchDispatchMode
from model import GPTConfig, make_model, get_batch
torch.set_num_threads(4)
assert torch.__version__.startswith('2.16.0')
calls, views, log, moved = Counter(), Counter(), [], Counter()   # moved: the bytes that a copy instead of each view would write
key = lambda t: t.untyped_storage().data_ptr()


class See(TorchDispatchMode):
    def __torch_dispatch__(self, f, types, args=(), kwargs=None):
        r = f(*args, **(kwargs or {})); n = str(f); calls[n] += 1
        first = next((a for a in args if torch.is_tensor(a)), None); out = r[0] if isinstance(r, (tuple, list)) else r
        if first is not None and torch.is_tensor(out) and key(out) == key(first) and not f._schema.is_mutable: views[n] += 1; moved[n] += sum(t.nbytes for t in (r if isinstance(r, (tuple, list)) else [r]))
        if 'scaled_dot' in n: log.append([n, list(out.shape), list(out.stride()), out.transpose(1, 2).is_contiguous(), out.nbytes])
        return r


cfg = GPTConfig(); model = make_model(cfg); x, y = get_batch(cfg, step=0)
with See(): logits, loss = model(x, y)
plain = dict(calls); calls_plain, views_plain, moved_plain = sum(calls.values()), dict(views), dict(moved); calls.clear()
with See(), torch.autocast('cpu', dtype=torch.bfloat16): model(x, y)
print(json.dumps({'calls with autocast': sum(calls.values()), 'device': 'cpu', 'loss': round(loss.item(), 4), 'calls': calls_plain, 'views': sum(views_plain.values()), 'by name': dict(views_plain), 'bytes if copied': moved_plain, 'attention': log[0], 'copies': plain.get('aten.clone.default', 0), 'all': plain}, indent=1))
