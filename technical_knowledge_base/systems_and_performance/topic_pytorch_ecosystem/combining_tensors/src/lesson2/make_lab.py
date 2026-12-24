"""PyTorch's answer to a + b for every pair of shapes in "Try it": lab.json, compared with the page by check_lab.mjs."""
import json, os, re, torch
H = os.path.dirname(os.path.abspath(__file__)); assert torch.__version__.startswith('2.16.0')
S = json.loads(re.search(r'const SHAPES=(\[\[.*?\]\]),sup', open(H + '/../parts/52_js_ct_lab.js').read()).group(1)); assert len(S) == 16


def one(a, b):
    try: return {'shape': list((torch.zeros(a) + torch.zeros(b)).shape)}
    except RuntimeError as e: return {'error': 'RuntimeError: ' + str(e).split('\n')[0]}


json.dump({'shapes': S, 'add': [[one(a, b) for b in S] for a in S]}, open(H + '/lab.json', 'w')); print(len(S) ** 2, 'pairs')
