"""Bring the source quotes of the Advanced tab up to the installed PyTorch: inputs/quotes.json. usage: python -B adv/quotes.py (torch 2.16.0)
Reads and rewrites the file. A Python quote of PyTorch must stand in the installed file at its line numbers; its link and version become the installed release.
torchao's quotes (v0.18.0) are left as they are, and so is the one C++ comment (v2.14.1, taken over from Extending PyTorch; the package has no C++ file).
timing_2.14.1.json is a copy of int8_forward_cpu from Extending PyTorch's src/inputs/timing.json."""
import json, os, torch
H = os.path.dirname(os.path.abspath(__file__)); F = H + '/inputs/quotes.json'; S = os.path.dirname(os.path.dirname(torch.__file__)); V = 'v' + torch.__version__.split('+')[0]; Q = json.load(open(F))
for k, q in Q.items():
    if '/ao/' in q['url'] or q['path'].endswith('.cpp'): continue
    assert '\n'.join(open(f"{S}/{q['path']}").read().split('\n')[q['first'] - 1:q['last']]) == q['text'], k
    q['url'] = f"https://github.com/pytorch/pytorch/blob/{V}/{q['path']}#L{q['first']}" + (f"-L{q['last']}" if q['last'] > q['first'] else ''); q['version'] = 'PyTorch ' + V
json.dump(Q, open(F, 'w'), indent=1); print(len(Q), 'quotes')
