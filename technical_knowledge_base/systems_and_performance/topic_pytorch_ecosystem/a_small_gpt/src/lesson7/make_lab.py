"""Writes parts/50_js_sg_0data.js from l7.json and the course's page: python -B lesson7/make_lab.py (after measure.py join)."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l7.json')); Q, B = D['proofs'], D['book']
level = lambda v: 0 if v <= 1e-5 else max(1, min(9, round(1 + 2 * (math.log10(v) + 4))))   # 1: 0.0001, 3: 0.001, 5: 0.01, 7: 0.1, 9: 1
d = {'window': D['programs']['window'], 'map': {k: [''.join(str(level(v)) for v in r) for r in Q[k]['map']] for k in ('right', 'mask', 'heads')},
     'val': {k: [round(v, 4) for v in B[k]['validation'].values()] for k in ('right', 'mask')}, 'heart': {k: Q[k]['curve'] for k in ('right', 'softmax')}}
open(H + '/../parts/50_js_sg_0data.js', 'w').write('// written by src/lesson7/make_lab.py from l7.json; do not edit by hand\nwindow.SGD=' + json.dumps(d, separators=(',', ':')) + ';\n')
