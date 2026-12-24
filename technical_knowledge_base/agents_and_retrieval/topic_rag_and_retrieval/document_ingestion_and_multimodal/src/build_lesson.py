"""Run by build.sh. Without arguments: writes parts/50_js_dt_data.js (what the lesson's figures need of runs/feature.json, runs/feature_read.json and runs/out.json).
With "slots": copies stdin to stdout and fills the reading times."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(f'{H}/runs/{f}'))
if sys.argv[1:] == ['slots']:
    t = json.load(open(f'{H}/reading_time.json')); F = {'READ': t['read'], 'ADV': t['adv']}; sys.stdout.write(re.sub(r'@@(\w+)@@', lambda m: F.get(m[1], m[0]), sys.stdin.read())); sys.exit()
f = J('feature.json'); d = {'size': f['size'], 'lines': [l[:4] for l in f['lines']], 'height': f['by height'], 'row': [x[:2] + [x[3] == 'AdvP3D3256'] for x in f['row IV']]}
assert len(f['lines']) == 119 and f['characters'] == 3867
if os.path.exists(f'{H}/runs/feature_read.json'): d['read'] = J('feature_read.json')
if os.path.exists(f'{H}/runs/out.json'):
    O = J('out.json'); d['out'] = O['figures']; g = O['page pictures']['digital']; n = g['vectors per page, median'] * g['numbers per vector'] * 2 / 1000
    d['img'] = {'rows': 31, 'cols': 24, 'table': [54, 632, 556, 720], 'store': [['Text of the page (average)', O['reading']['truth']['characters per page'] / 1000, 'c1'], ['One vector', g['numbers per vector'] * 2 / 1000, 'c3'], ['One vector per patch', n, 'c4']]}   # 31 x 24 patches: the processor's grid for this page
open(f'{H}/parts/50_js_dt_data.js', 'w').write('// written by src/build_lesson.py from src/runs/; do not edit by hand\nwindow.DTD=' + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + ';\n')
