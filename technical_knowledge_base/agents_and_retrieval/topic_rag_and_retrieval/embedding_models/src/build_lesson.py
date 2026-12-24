"""Run by build.sh. Without arguments: writes parts/50_js_sm_data.js (what the lesson's figures need of runs/out.json).
With "code": copies stdin to stdout, fills the lesson's slots (the code of runs/dense.py, its output, the reading times) and the Advanced tab's @@key@@ from facts.json."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
if sys.argv[1:] == ['code']:
    src = open(f'{H}/runs/dense.py').read().split('# --- on the page: begin\n')[1].split('# --- on the page: end')[0].strip('\n').replace(', revision=REV', '')
    src = re.sub(r'(#.*)$', r'<span class="c">\1</span>', html.escape(src, quote=False), flags=re.M)
    t = json.load(open(f'{H}/reading_time.json')); F = json.load(open(f'{H}/facts.json')) | {'CODE': src, 'CODEOUT': html.escape(open(f'{H}/runs/dense.out').read().strip(), quote=False), 'READ': t['read'], 'ADV': t['adv']}
    sys.stdout.write(re.sub(r'@@(\w+)@@', lambda m: F.get(m[1], m[0]), sys.stdin.read())); sys.exit()
o = json.load(open(f'{H}/runs/out.json')); T = o['tiny']; L = o['library']; S = o['scale']
d = {'twins': T['twins'], 'claimLen': T['claim obesity']['length of the mean'], 'unit': T['unit vectors, first 8'], 'weight': T['weight, first 8'], 'weightCos': T['weight, cosines after the network'],
     'obesity': L['obesity, first five']['minilm'], 'quad': L['188']['first 3, bm25 and minilm'] if '188' in L else None, 'cut': o['cut']['twins'], 'scale': S, 'two': o['two']}
assert T['twins']['tokens'][0] == '[CLS]' and len(T['twins']['tokens']) == 25 and sum(d['quad'].values()) == 188
open(f'{H}/parts/50_js_sm_data.js', 'w').write('// written by src/build_lesson.py from src/runs/out.json; do not edit by hand\nwindow.SMD=' + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + ';\n')
