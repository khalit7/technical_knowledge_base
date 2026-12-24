"""Collects the canonical numbers into numbers.json: by_hand.py, runs/measured.json, failures/outputs.json, and the GPU's runs when they exist."""
import json, os
import by_hand
HERE = os.path.dirname(os.path.realpath(__file__))
load = lambda f: json.load(open(os.path.join(HERE, f)))
fails = load('failures/outputs.json')
out = {'about': "Canonical numbers of the PyTorch course's running world. Written by build_numbers.py; quote from here. by_hand is worked out again with NumPy and PyTorch in check_world.py. Losses are means per character, natural logarithm.",
       'by_hand': by_hand.facts(), 'measured': load('runs/measured.json'), 'failures': {k: v for k, v in fails.items() if isinstance(v, dict)}, 'torch of the failures': fails['torch']}
for v in out['failures'].values():
    v.pop('log', None)                     # the logs stay in failures/outputs.json
out['gpu'] = {}
if os.path.exists(HERE + '/runs/gpu_gpt.json'):
    out['gpu'] = {'gpt': load('runs/gpu_gpt.json'), 'timer (f09)': open(HERE + '/runs/gpu_timer.txt').read().splitlines()}
else:
    out['gpu'] = 'not run yet: sh gpu/run.sh, then python build_numbers.py'


def write(v, depth=0):
    flat = json.dumps(v)
    if not isinstance(v, (dict, list)) or len(flat) <= 150 or not v:
        return flat
    pad = ' ' * (depth + 1)
    items = [json.dumps(k) + ': ' + write(w, depth + 1) for k, w in v.items()] if isinstance(v, dict) else [write(w, depth + 1) for w in v]
    a, b = '{}' if isinstance(v, dict) else '[]'
    return a + '\n' + ',\n'.join(pad + i for i in items) + '\n' + ' ' * depth + b


open(HERE + '/numbers.json', 'w').write(write(out) + '\n')
print('numbers.json', os.path.getsize(HERE + '/numbers.json'), 'bytes')
