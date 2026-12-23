"""Run by build.sh. Without arguments: writes parts/50_js_sw_data.js (what the figures need of runs/out.json).
With "code": copies stdin to stdout and puts the page's code, taken from runs/bm25.py, and the measured reading time into their slots."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
if sys.argv[1:] == ['code']:
    src = open(f'{H}/runs/bm25.py').read(); src = src.split('# --- on the page: begin\n')[1].split('# --- on the page: end')[0].strip('\n')
    src = 'import math\n\n' + src; src = re.sub(r'(#.*)$', r'<span class="c">\1</span>', html.escape(src, quote=False), flags=re.M)
    t = json.load(open(f'{H}/reading_time.json')); sys.stdout.write(sys.stdin.read().replace('@@CODE@@', src).replace('@@READ@@', t['read']).replace('@@ADV@@', t['adv'])); sys.exit()
o = json.load(open(f'{H}/runs/out.json')); ex = o['example']['self-harm']; pm = o['spelling']['polymeal']
d = {'N': 5183, 'idf': [[w, pm['df'][w], pm['idf'][w]] for w in pm['words']] + [['we', 3439, None]],
     'top': [[r['title'], r['score'], r['marked']] for r in ex['rows'][:5]], 'grid': {k: o['grid'][k] for k in ('train', 'test')}}
assert dict(o['library']['longest lists'])['we'] == 3439
open(f'{H}/parts/50_js_sw_data.js', 'w').write('// written by src/build_data.py from src/runs/out.json; do not edit by hand\nwindow.SWD=' + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + ';\n')
