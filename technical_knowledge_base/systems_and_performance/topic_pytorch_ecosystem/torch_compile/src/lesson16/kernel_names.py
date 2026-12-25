"""The kernels that one step of the small GPT (no update) hands to the card, by name with their counts, eager and compiled. Prints one JSON line."""
import collections, json, torch
from torch.profiler import profile
from model import GPTConfig, get_batch, make_model
c = GPTConfig(); x, y = get_batch(c, 0, 'cuda'); R = {}
for n in ('eager', 'compiled'):
    m = make_model(c, 'cuda'); f = torch.compile(m) if n == 'compiled' else m
    for _ in range(3): f(x, y)[1].backward(); m.zero_grad()
    for part in ('forward', 'backward'):
        if part == 'backward': l = f(x, y)[1]; torch.cuda.synchronize()
        with profile() as p: l = f(x, y)[1] if part == 'forward' else l.backward(); torch.cuda.synchronize()
        R[f'{n} {part}'] = dict(collections.Counter(e.name()[:60] for e in p.profiler.kineto_results.events() if str(e.device_type()).endswith('CUDA') and not e.name().startswith('Mem')))
print('JSON ' + json.dumps(R))
